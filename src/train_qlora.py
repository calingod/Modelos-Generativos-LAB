"""Ajuste QLoRA de Qwen2.5-Instruct para IntentAug.

  python src/train_qlora.py --smoke            # ensayo: 5 pasos, subconjunto pequeño
  python src/train_qlora.py                    # ajuste con la configuración completa
  python src/train_qlora.py --resume           # reanuda desde el último checkpoint del run
  python src/train_qlora.py --max-length 1024  # si falta VRAM (queda registrado)

Artefactos en artifacts/runs/<run_name>/ (env, datos, máscara, logs, checkpoints, prueba
de recarga) y artifacts/adapter/<run_name>/ (adaptador + tokenizer + base fijada).
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import gc
import hashlib
import json
import platform
import sys
from pathlib import Path

import torch
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, build_messages, cited_ids, file_sha256, read_jsonl  # noqa: E402
from inference import pick_compute_dtype, reload_test  # noqa: E402

IGNORE = -100


# ------------------------------------------------------------------ entorno
def env_report() -> dict:
    import importlib.metadata as md
    pk = {}
    for p in ["torch", "transformers", "peft", "trl", "accelerate", "bitsandbytes", "datasets", "huggingface_hub", "safetensors"]:
        try:
            pk[p] = md.version(p)
        except md.PackageNotFoundError:
            pk[p] = None
    rep = {"python": platform.python_version(), "platform": platform.platform(), "packages": pk,
           "cuda_available": torch.cuda.is_available(), "torch_cuda": torch.version.cuda}
    if torch.cuda.is_available():
        p = torch.cuda.get_device_properties(0)
        rep.update(gpu=p.name, vram_gb=round(p.total_memory / 2**30, 2), capability=f"{p.major}.{p.minor}",
                   bf16_supported=torch.cuda.is_bf16_supported(), n_gpus=torch.cuda.device_count())
    return rep


def resolve_revision(model_id: str, revision: str | None, local: bool) -> str | None:
    """Comprueba que la revisión fijada existe en el Hub y devuelve el sha completo."""
    if local or not revision:
        return revision
    from huggingface_hub import HfApi
    try:
        info = HfApi().model_info(model_id, revision=revision)
    except Exception as e:  # HF_HUB_OFFLINE=1 o sin red (12-12-2026): se verifica la misma revisión en la caché local
        from huggingface_hub import try_to_load_from_cache
        cached = try_to_load_from_cache(model_id, "config.json", revision=revision)
        if len(revision) == 40 and isinstance(cached, str):
            print(f"[revisión] Hub no disponible ({type(e).__name__}); {revision} encontrada en la caché local")
            return revision
        raise SystemExit(f"No se pudo verificar la revisión {revision} ni en el Hub ni en la caché: {e}")
    if not info.sha.startswith(revision[:7]):
        raise SystemExit(f"La revisión {revision} resolvió a {info.sha}; revise la configuración.")
    return info.sha


# --------------------------------------------------------- tokenización + máscara
def render(tok, rec: dict) -> tuple[str, str]:
    full = tok.apply_chat_template(build_messages(rec, include_target=True), tokenize=False)
    prompt = tok.apply_chat_template(build_messages(rec, include_target=False), tokenize=False, add_generation_prompt=True)
    return prompt, full


def encode_with_mask(tok, rec: dict) -> dict:
    """Tokeniza la conversación y enmascara todo salvo la respuesta objetivo + fin de turno.

    Se usan offsets de caracteres: es independiente de cómo el BPE parta la frontera y de
    si la plantilla soporta `return_assistant_tokens_mask`.
    """
    prompt, full = render(tok, rec)
    if not full.startswith(prompt):
        raise ValueError(f"{rec['id']}: el prompt de generación no es prefijo de la conversación completa")
    resp = rec["expected_response"]
    start = len(prompt)
    if full[start:start + len(resp)] != resp:
        pos = full.find(resp, start)
        if pos < 0:
            raise ValueError(f"{rec['id']}: no se ubicó la respuesta en el texto renderizado")
        start = pos
    suffix = full[start + len(resp):]
    end = start + len(resp) + len(suffix.rstrip())  # incluye <|im_end|>, excluye el salto final
    enc = tok(full, add_special_tokens=False, return_offsets_mapping=True)
    labels = [tid if (e > start and s < end) else IGNORE for tid, (s, e) in zip(enc["input_ids"], enc["offset_mapping"])]
    return {"input_ids": enc["input_ids"], "attention_mask": [1] * len(enc["input_ids"]), "labels": labels}


def apply_length_policy(tok, rec: dict, max_len: int) -> tuple[dict | None, str]:
    """Si excede max_len: quita fragmentos no citados, luego turnos antiguos del historial.
    Nunca recorta la respuesta objetivo ni la evidencia citada."""
    rec = copy.deepcopy(rec)
    n = len(encode_with_mask(tok, rec)["input_ids"])
    if n <= max_len:
        return rec, "ok"
    cited = set(cited_ids(rec["expected_response"]))
    for c in [c for c in reversed(rec["contexts"]) if c["chunk_id"] not in cited]:
        rec["contexts"].remove(c)
        if len(encode_with_mask(tok, rec)["input_ids"]) <= max_len:
            return rec, "contextos_no_citados_eliminados"
    while len(rec.get("history", [])) >= 2:
        rec["history"] = rec["history"][2:]
        if len(encode_with_mask(tok, rec)["input_ids"]) <= max_len:
            return rec, "historial_recortado"
    return None, f"excede max_length={max_len} conservando respuesta y evidencia citada ({n} tokens)"


def build_split(tok, records: list[dict], max_len: int) -> tuple[list[dict], list[dict]]:
    out, report = [], []
    for r in records:
        r2, why = apply_length_policy(tok, r, max_len)
        if r2 is None:
            report.append({"id": r["id"], "accion": "excluido", "motivo": why})
            continue
        if why != "ok":
            report.append({"id": r["id"], "accion": "ajustado", "motivo": why})
        e = encode_with_mask(tok, r2)
        if not any(l != IGNORE for l in e["labels"]):
            report.append({"id": r["id"], "accion": "excluido", "motivo": "sin tokens objetivo"})
            continue
        e["id"] = r["id"]
        out.append(e)
    return out, report


class Collator:
    def __init__(self, pad_id: int):
        self.pad_id = pad_id

    def __call__(self, feats):
        m = max(len(f["input_ids"]) for f in feats)
        b = {"input_ids": [], "attention_mask": [], "labels": []}
        for f in feats:
            pad = m - len(f["input_ids"])
            b["input_ids"].append(f["input_ids"] + [self.pad_id] * pad)
            b["attention_mask"].append(f["attention_mask"] + [0] * pad)
            b["labels"].append(f["labels"] + [IGNORE] * pad)
        return {k: torch.tensor(v) for k, v in b.items()}


def mask_check(tok, feats: list[dict], collator: Collator, path: Path, n: int = 2) -> dict:
    """Inspecciona un batch: tokens objetivo activos, padding y prompt enmascarados."""
    batch = collator(feats[:n])
    lines, summary = [], []
    for i in range(batch["input_ids"].shape[0]):
        ids, lab, att = batch["input_ids"][i], batch["labels"][i], batch["attention_mask"][i]
        active = lab != IGNORE
        n_act = int(active.sum())
        pad_masked = bool((lab[att == 0] == IGNORE).all())
        first = int(active.nonzero()[0]) if n_act else -1
        prompt_txt = tok.decode(ids[:first]) if first > 0 else ""
        target_txt = tok.decode(ids[active])
        assert n_act > 0, "batch sin tokens objetivo"
        assert pad_masked, "hay padding sin enmascarar"
        assert "<|im_start|>system" not in target_txt and "<|im_start|>user" not in target_txt, "sistema/usuario dentro del objetivo"
        summary.append({"id": feats[i]["id"], "tokens": int(att.sum()), "objetivo": n_act, "padding_enmascarado": pad_masked,
                        "termina_en": tok.decode(ids[active][-2:])})
        lines += [f"===== {feats[i]['id']} | total={int(att.sum())} objetivo={n_act}",
                  "----- ENMASCARADO (final del prompt):", prompt_txt[-300:],
                  "----- OBJETIVO (lo único que aporta a la pérdida):", target_txt, ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return {"ejemplos": summary}


# ------------------------------------------------------------------ callback
def make_logger_callback(path: Path):
    from transformers import TrainerCallback

    class JsonlLogger(TrainerCallback):
        def on_log(self, args, state, control, logs=None, **kw):
            row = {"step": state.global_step, "epoch": state.epoch, "time": dt.datetime.now().isoformat(timespec="seconds"), **(logs or {})}
            if torch.cuda.is_available():
                row["mem_alloc_mb"] = round(torch.cuda.memory_allocated() / 2**20, 1)
                row["mem_peak_mb"] = round(torch.cuda.max_memory_allocated() / 2**20, 1)
                row["mem_reserved_mb"] = round(torch.cuda.memory_reserved() / 2**20, 1)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            loss = logs.get("loss") if logs else None
            if loss is not None and (loss != loss or loss in (float("inf"), float("-inf"))):
                raise RuntimeError(f"pérdida inválida en el paso {state.global_step}: {loss}")

    return JsonlLogger()


def fingerprint(cfg: dict, data_hashes: dict) -> str:
    keep = {k: v for k, v in cfg.items() if k not in ("run_name",)}
    return hashlib.sha256(json.dumps([keep, data_hashes], sort_keys=True).encode()).hexdigest()[:16]


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "configs" / "train_qlora.yaml"))
    ap.add_argument("--smoke", action="store_true", help="ensayo corto: 5 pasos, 16/4 ejemplos")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--force", action="store_true", help="reanudar aunque cambien config o datos")
    ap.add_argument("--run-name", default=None)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--max-length", type=int, default=None)
    ap.add_argument("--grad-accum", type=int, default=None)
    ap.add_argument("--model-path", default=None, help="ruta local del modelo base (anula model.id)")
    ap.add_argument("--no-quant", action="store_true", help="sin 4 bits (solo pruebas en CPU)")
    ap.add_argument("--skip-reload", action="store_true")
    a = ap.parse_args()

    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    if a.run_name:
        cfg["run_name"] = a.run_name
    if a.smoke and not a.run_name:
        cfg["run_name"] += "_smoke"
    if a.max_length:
        cfg["data"]["max_length"] = a.max_length
    if a.grad_accum:
        cfg["training"]["gradient_accumulation_steps"] = a.grad_accum
    if a.model_path:
        cfg["model"]["local_path"] = a.model_path
    if a.no_quant:
        cfg["quantization"]["enabled"] = False
    T = cfg["training"]

    run_dir = ROOT / T["output_root"] / cfg["run_name"]
    adapter_dir = ROOT / "artifacts" / "adapter" / cfg["run_name"]
    run_dir.mkdir(parents=True, exist_ok=True)

    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer, TrainingArguments, set_seed
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

    env = env_report()
    print(json.dumps(env, indent=1))
    quant = cfg["quantization"]["enabled"] and torch.cuda.is_available()
    if cfg["quantization"]["enabled"] and not torch.cuda.is_available():
        raise SystemExit("No hay GPU CUDA: QLoRA necesita GPU. Use Colab (T4) o su RTX 4060; --no-quant es solo para pruebas.")
    set_seed(T["seed"])

    local = cfg["model"].get("local_path")
    base_path = local or cfg["model"]["id"]
    revision = None if local else resolve_revision(cfg["model"]["id"], cfg["model"].get("revision"), False)
    print(f"Base: {base_path} @ {revision}")

    tok = AutoTokenizer.from_pretrained(base_path, revision=revision)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "right"

    # ---------------- datos
    train_recs = read_jsonl(ROOT / cfg["data"]["train"])
    val_recs = read_jsonl(ROOT / cfg["data"]["validation"])
    if a.smoke:
        train_recs, val_recs = train_recs[:16], val_recs[:4]
    max_len = cfg["data"]["max_length"]
    train_feats, rep_t = build_split(tok, train_recs, max_len)
    val_feats, rep_v = build_split(tok, val_recs, max_len)
    lens = [len(f["input_ids"]) for f in train_feats]
    data_hashes = {k: file_sha256(ROOT / cfg["data"][k]) for k in ("train", "validation")}
    data_report = {
        "train_file": cfg["data"]["train"], "validation_file": cfg["data"]["validation"], "sha256": data_hashes,
        "n_train": len(train_feats), "n_validation": len(val_feats),
        "review_status_train": {s: sum(r["review_status"] == s for r in train_recs) for s in {r["review_status"] for r in train_recs}},
        "fuentes_train": sorted({r.get("source_dataset", "") for r in train_recs}),
        "tokens_train": {"min": min(lens), "max": max(lens), "mean": round(sum(lens) / len(lens), 1)},
        "ajustes_longitud": rep_t + rep_v, "max_length": max_len, "smoke": a.smoke,
    }
    (run_dir / "data_report.json").write_text(json.dumps(data_report, ensure_ascii=False, indent=2), encoding="utf-8")
    collator = Collator(tok.pad_token_id)
    mc = mask_check(tok, train_feats, collator, run_dir / "mask_check.txt")
    print("Máscara OK:", json.dumps(mc, ensure_ascii=False))

    # ---------------- reanudación coherente
    fp = fingerprint(cfg, data_hashes)
    cfg_path = run_dir / "run_config.json"
    if a.resume and cfg_path.exists():
        old = json.loads(cfg_path.read_text(encoding="utf-8"))
        if old.get("fingerprint") != fp and not a.force:
            raise SystemExit("La configuración o los datos cambiaron desde el checkpoint. Use otro --run-name o --force.")
    has_ckpt = any(run_dir.glob("checkpoint-*"))
    if has_ckpt and not a.resume:
        raise SystemExit(f"{run_dir} ya tiene checkpoints. Use --resume o un --run-name nuevo.")
    cfg_path.write_text(json.dumps({"config": cfg, "fingerprint": fp, "resolved_revision": revision,
                                    "started_at": dt.datetime.now().isoformat(timespec="seconds"), "argv": sys.argv},
                                   ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "env.json").write_text(json.dumps(env, indent=2), encoding="utf-8")

    # ---------------- modelo
    dtype = pick_compute_dtype(cfg["quantization"]["compute_dtype"])
    mk = dict(revision=revision, dtype=dtype, attn_implementation=cfg["model"].get("attn_implementation", "sdpa"))
    if quant:
        mk["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type=cfg["quantization"]["quant_type"],
            bnb_4bit_use_double_quant=cfg["quantization"]["double_quant"], bnb_4bit_compute_dtype=dtype)
        mk["device_map"] = {"": 0}  # una sola GPU
    elif torch.cuda.is_available():
        mk["device_map"] = {"": 0}
    model = AutoModelForCausalLM.from_pretrained(base_path, **mk)
    model.config.use_cache = False
    gc_kwargs = {"use_reentrant": False}
    if quant:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=T["gradient_checkpointing"],
                                                gradient_checkpointing_kwargs=gc_kwargs)
    elif T["gradient_checkpointing"]:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs=gc_kwargs)
        model.enable_input_require_grads()
    L = cfg["lora"]
    model = get_peft_model(model, LoraConfig(r=L["r"], lora_alpha=L["alpha"], lora_dropout=L["dropout"],
                                             target_modules=L["target_modules"], bias="none", task_type="CAUSAL_LM"))
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"Parámetros entrenables: {trainable:,} de {total:,} ({100 * trainable / total:.3f} %)")
    assert trainable > 0, "los adaptadores no tienen parámetros entrenables"

    # ---------------- entrenamiento
    smoke_steps = a.max_steps or (5 if a.smoke else None)
    strat = "steps" if smoke_steps else T["eval_strategy"]
    use_bf16 = dtype == torch.bfloat16 and torch.cuda.is_available()
    use_fp16 = dtype == torch.float16 and torch.cuda.is_available()
    optim = T["optim"] if quant else "adamw_torch"
    args = TrainingArguments(
        output_dir=str(run_dir),
        per_device_train_batch_size=T["per_device_train_batch_size"],
        per_device_eval_batch_size=T["per_device_eval_batch_size"],
        gradient_accumulation_steps=T["gradient_accumulation_steps"],
        learning_rate=T["learning_rate"],
        num_train_epochs=T["num_train_epochs"],
        max_steps=smoke_steps or -1,
        lr_scheduler_type=T["lr_scheduler_type"],
        warmup_steps=T["warmup_steps"],
        weight_decay=T["weight_decay"],
        max_grad_norm=T["max_grad_norm"],
        optim=optim,
        bf16=use_bf16, fp16=use_fp16,
        logging_steps=T["logging_steps"],
        eval_strategy=strat, save_strategy=strat,
        eval_steps=smoke_steps, save_steps=smoke_steps,
        save_total_limit=T["save_total_limit"],
        load_best_model_at_end=True, metric_for_best_model="eval_loss", greater_is_better=False,
        gradient_checkpointing=T["gradient_checkpointing"] and not quant,  # con kbit ya lo activa prepare_model_for_kbit_training
        gradient_checkpointing_kwargs=gc_kwargs,
        seed=T["seed"], data_seed=T["seed"],
        report_to="none",
        remove_unused_columns=False,
    )
    strip = lambda fs: [{k: f[k] for k in ("input_ids", "attention_mask", "labels")} for f in fs]  # noqa: E731
    trainer = Trainer(model=model, args=args, data_collator=collator, train_dataset=strip(train_feats),
                      eval_dataset=strip(val_feats), processing_class=tok,
                      callbacks=[make_logger_callback(run_dir / "train_log.jsonl")])
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    t0 = dt.datetime.now()
    result = trainer.train(resume_from_checkpoint=True if (a.resume and has_ckpt) else None)
    secs = (dt.datetime.now() - t0).total_seconds()
    final_eval = trainer.evaluate()

    # ---------------- guardado del adaptador
    adapter_dir.mkdir(parents=True, exist_ok=True)
    trainer.model.save_pretrained(str(adapter_dir))
    tok.save_pretrained(str(adapter_dir))
    base_meta = {"base_model": cfg["model"]["id"], "base_path": base_path, "revision": revision, "quantized": quant,
                 "compute_dtype": str(dtype).replace("torch.", ""), "run_name": cfg["run_name"],
                 "best_checkpoint": trainer.state.best_model_checkpoint, "best_eval_loss": trainer.state.best_metric}
    (adapter_dir / "intentaug_base.json").write_text(json.dumps(base_meta, indent=2), encoding="utf-8")
    (adapter_dir / "LEEME.md").write_text(
        f"# Adaptador LoRA IntentAug ({cfg['run_name']})\n\nBase: `{cfg['model']['id']}` @ `{revision}`\n"
        f"Datos: {data_report['n_train']} ejemplos de entrenamiento, estado {data_report['review_status_train']}.\n\n"
        "```python\nfrom transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig\nfrom peft import PeftModel\nimport torch\n"
        f"base = AutoModelForCausalLM.from_pretrained('{cfg['model']['id']}', revision='{revision}',\n"
        "    quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4',\n"
        "        bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16), device_map={'': 0})\n"
        "model = PeftModel.from_pretrained(base, 'RUTA/AL/ADAPTADOR')\ntok = AutoTokenizer.from_pretrained('RUTA/AL/ADAPTADOR')\n```\n",
        encoding="utf-8")
    summary = {
        "finished_at": dt.datetime.now().isoformat(timespec="seconds"), "train_seconds": round(secs, 1),
        "global_steps": trainer.state.global_step, "train_loss": result.training_loss, "final_eval": final_eval,
        "best_checkpoint": trainer.state.best_model_checkpoint, "best_eval_loss": trainer.state.best_metric,
        "peak_mem_mb": round(torch.cuda.max_memory_allocated() / 2**20, 1) if torch.cuda.is_available() else None,
        "trainable_params": trainable, "adapter_dir": str(adapter_dir.relative_to(ROOT)),
    }
    (run_dir / "log_history.json").write_text(json.dumps(trainer.state.log_history, indent=2), encoding="utf-8")
    (run_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))

    # ---------------- liberar y recargar desde disco
    if not a.skip_reload:
        del trainer, model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        print("\nPrueba de recarga desde disco...")
        reload_test(str(adapter_dir), val_recs[:3], run_dir / "reload_test.json",
                    max_new_tokens=cfg["generation"]["max_new_tokens"] if not a.no_quant else 32)


if __name__ == "__main__":
    main()
