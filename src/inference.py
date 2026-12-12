"""Carga de Qwen base (+ adaptador LoRA opcional) y generación con medición de rendimiento.

Prueba de recarga desde disco:
  python src/inference.py --adapter artifacts/adapter/qwen15b_qlora_ensayo_v1 --n 3
Consulta libre con evidencia del corpus recuperada por el RAG:
  python src/inference.py --adapter artifacts/adapter/qwen15b_qlora_ensayo_v1 --query "El cajero se quedó con mi tarjeta" --rag
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, build_messages, read_jsonl  # noqa: E402


def pick_compute_dtype(pref: str = "auto"):
    if pref == "bf16":
        return torch.bfloat16
    if pref == "fp16":
        return torch.float16
    if torch.cuda.is_available():
        return torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    return torch.float32


def load_model(base: str, revision: str | None = None, adapter: str | None = None, quantize: bool = True,
               compute_dtype: str = "auto", attn: str = "sdpa"):
    """Devuelve (model, tokenizer). Con adapter, el modelo es un PeftModel (permite disable_adapter())."""
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    dtype = pick_compute_dtype(compute_dtype)
    tok_src = adapter if adapter and (Path(adapter) / "tokenizer_config.json").exists() else base
    tok = AutoTokenizer.from_pretrained(tok_src, revision=None if tok_src == adapter else revision)
    kwargs = dict(revision=revision, attn_implementation=attn)
    if quantize and torch.cuda.is_available():
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dtype)
        kwargs["dtype"] = dtype
        kwargs["device_map"] = {"": 0}
    else:
        kwargs["dtype"] = dtype
        if torch.cuda.is_available():
            kwargs["device_map"] = {"": 0}
    model = AutoModelForCausalLM.from_pretrained(base, **kwargs)
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    model.config.use_cache = True
    return model, tok


def load_merged(base: str, revision: str | None, adapter: str, compute_dtype: str = "bf16", attn: str = "sdpa"):
    """SOLO DEMO (12-12-2026): base en bf16 (sin cuantizar) + adaptador fusionado con merge_and_unload().
    Evita la descuantización NF4 y las capas LoRA separadas en cada paso, para bajar la latencia. Ocupa ~3 GB de VRAM.
    La evaluación sigue en NF4 sin fusionar (load_model), que es el modelo que se reporta. Sin disable_adapter()."""
    model, tok = load_model(base, revision, adapter, quantize=False, compute_dtype=compute_dtype, attn=attn)
    model = model.merge_and_unload()
    model.eval()
    model.config.use_cache = True
    return model, tok


def generate_stream(model, tok, messages: list[dict], max_new_tokens: int = 512):
    """Generación greedy en streaming (misma decodificación que generate()). Produce ("parcial", texto_acumulado) mientras
    genera y al final ("fin", dict con text, prompt_tokens, new_tokens, ttft_s, total_s, peak_mem_mb)."""
    import threading
    from transformers import TextIteratorStreamer

    prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    enc = tok(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
    streamer = TextIteratorStreamer(tok, skip_prompt=True, skip_special_tokens=True)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
    result = {}

    def run():
        with torch.no_grad():
            result["out"] = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False, temperature=None,
                                           top_p=None, top_k=None, eos_token_id=_eos_ids(tok, model),
                                           pad_token_id=tok.pad_token_id, streamer=streamer)
    t0 = time.perf_counter()
    th = threading.Thread(target=run, daemon=True)
    th.start()
    text, t_first = "", None
    for piece in streamer:
        if piece and t_first is None:
            t_first = time.perf_counter()
        text += piece
        yield "parcial", text
    th.join()
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    t1 = time.perf_counter()
    new = result["out"][0, enc["input_ids"].shape[1]:]
    yield "fin", {
        "text": tok.decode(new, skip_special_tokens=True).strip(),
        "prompt_tokens": int(enc["input_ids"].shape[1]),
        "new_tokens": int(new.shape[0]),
        "ttft_s": round((t_first or t1) - t0, 4),
        "total_s": round(t1 - t0, 4),
        "peak_mem_mb": round(torch.cuda.max_memory_allocated() / 2**20, 1) if torch.cuda.is_available() else None,
    }


def _eos_ids(tok, model):
    ids = model.generation_config.eos_token_id
    ids = list(ids) if isinstance(ids, (list, tuple)) else ([ids] if ids is not None else [])
    for t in ("<|im_end|>", "<|endoftext|>"):
        tid = tok.convert_tokens_to_ids(t)
        if isinstance(tid, int) and tid >= 0 and tid != tok.unk_token_id and tid not in ids:
            ids.append(tid)
    return ids


@torch.no_grad()
def generate(model, tok, messages: list[dict], max_new_tokens: int = 512, do_sample: bool = False) -> dict:
    from transformers import StoppingCriteria, StoppingCriteriaList

    class FirstToken(StoppingCriteria):
        t_first = None

        def __call__(self, input_ids, scores, **kw):
            if self.t_first is None:
                self.t_first = time.perf_counter()
            return torch.zeros(input_ids.shape[0], dtype=torch.bool, device=input_ids.device)

    prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    enc = tok(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
    ft = FirstToken()
    t0 = time.perf_counter()
    out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=do_sample,
                         temperature=None, top_p=None, top_k=None,
                         eos_token_id=_eos_ids(tok, model), pad_token_id=tok.pad_token_id,
                         stopping_criteria=StoppingCriteriaList([ft]))
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    t1 = time.perf_counter()
    new = out[0, enc["input_ids"].shape[1]:]
    return {
        "text": tok.decode(new, skip_special_tokens=True).strip(),
        "prompt_tokens": int(enc["input_ids"].shape[1]),
        "new_tokens": int(new.shape[0]),
        "ttft_s": round((ft.t_first or t1) - t0, 4),
        "total_s": round(t1 - t0, 4),
        "peak_mem_mb": round(torch.cuda.max_memory_allocated() / 2**20, 1) if torch.cuda.is_available() else None,
    }


def reload_test(adapter_dir: str, records: list[dict], out_path: Path | None = None, max_new_tokens: int = 512) -> list[dict]:
    """Carga base fijada + adaptador desde disco y genera para algunos registros."""
    meta = json.loads((Path(adapter_dir) / "intentaug_base.json").read_text(encoding="utf-8"))
    model, tok = load_model(meta["base_path"], meta.get("revision"), adapter_dir, quantize=meta.get("quantized", True))
    results = []
    for r in records:
        g = generate(model, tok, build_messages(r, include_target=False), max_new_tokens=max_new_tokens)
        results.append({"id": r["id"], "query": r["query"], "expected_response": r.get("expected_response"), **g})
        print(f"\n--- {r['id']} | {g['new_tokens']} tokens, {g['total_s']} s\nQ: {r['query']}\nA: {g['text']}")
    if out_path:
        out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True, help="carpeta del adaptador (contiene intentaug_base.json)")
    ap.add_argument("--data", default=str(ROOT / "data" / "processed" / "validation.jsonl"))
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--query", default=None)
    ap.add_argument("--rag", action="store_true", help="recuperar evidencia del índice Chroma para --query")
    ap.add_argument("--max-new-tokens", type=int, default=512)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.query:
        contexts = []
        if a.rag:
            from retrieval import Retriever
            contexts = Retriever().search(a.query)
        recs = [{"id": "manual", "query": a.query, "history": [], "contexts": contexts}]
    else:
        recs = read_jsonl(Path(a.data))[: a.n]
    reload_test(a.adapter, recs, Path(a.out) if a.out else None, a.max_new_tokens)


if __name__ == "__main__":
    main()
