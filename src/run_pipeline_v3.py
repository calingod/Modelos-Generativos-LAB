"""Pipeline nocturno del v3 BORRADOR: una sola tarea de GPU a la vez, en secuencia, sin supervisión.

  python src/run_pipeline_v3.py

Pasos (cada uno con su log en artifacts/runs/pipeline_v3/; estado en estado.json):
  1 smoke      train_qlora.py --smoke con configs/train_qlora_v3.yaml + revisión automática de mask_check.txt y memoria
  2 train      ajuste completo (solo si 1 pasó)
  3 indice     reconstruye el índice Chroma si no contiene exactamente los fragmentos del corpus vigente
  4 val_ret    evaluate.py validation, evidencia recuperada dense k=6, A y B (requiere 2 y 3)
  5 robustez   evaluate.py robustez, evidencia gold (contexts propios), A y B (requiere 2)
  6 val_gold   evaluate.py validation, evidencia gold, solo B (solo si 4 y 5 terminaron bien)
Si un paso falla, se registra el error y se sigue con los pasos que no dependen de él. Nunca usa data/processed/test.jsonl.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = str(ROOT / ".venv" / "Scripts" / "python.exe") if (ROOT / ".venv" / "Scripts" / "python.exe").exists() else sys.executable
OUT = ROOT / "artifacts" / "runs" / "pipeline_v3"
CFG = "configs/train_qlora_v3.yaml"
RUN = "qwen15b_qlora_v3_borrador"
ADAPTER = f"artifacts/adapter/{RUN}"
E5_REV = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
ALLOC = "per_process_memory_fraction:0.85,garbage_collection_threshold:0.7,max_split_size_mb:128"
VRAM_MB = 8188
MEM_LIMIT_MB = 0.85 * VRAM_MB  # tope del asignador

ENV = dict(os.environ, PYTORCH_CUDA_ALLOC_CONF=ALLOC, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
state = {"inicio": dt.datetime.now().isoformat(timespec="seconds"), "pasos": {}}


def save():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "estado.json").write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")


def run(name: str, args: list[str]) -> bool:
    log = OUT / f"{name}.log"
    t0 = dt.datetime.now()
    state["pasos"][name] = {"estado": "corriendo", "inicio": t0.isoformat(timespec="seconds"), "comando": " ".join(args), "log": str(log)}
    save()
    with open(log, "w", encoding="utf-8") as f:
        f.write(f"$ {' '.join(args)}\nPYTORCH_CUDA_ALLOC_CONF={ALLOC}\n\n")
        f.flush()
        p = subprocess.run(args, cwd=ROOT, env=ENV, stdout=f, stderr=subprocess.STDOUT)
    ok = p.returncode == 0
    state["pasos"][name].update(estado="ok" if ok else "fallo", codigo=p.returncode,
                                fin=dt.datetime.now().isoformat(timespec="seconds"),
                                segundos=round((dt.datetime.now() - t0).total_seconds(), 1))
    if not ok:
        tail = log.read_text(encoding="utf-8", errors="replace").splitlines()[-25:]
        state["pasos"][name]["error"] = "\n".join(tail)
    save()
    return ok


def skip(name: str, why: str):
    state["pasos"][name] = {"estado": "omitido", "motivo": why}
    save()


def check(name: str, fn) -> bool:
    try:
        res = fn()
        state["pasos"][name] = {"estado": "ok" if res["ok"] else "fallo", **res}
    except Exception:  # noqa: BLE001
        state["pasos"][name] = {"estado": "fallo", "error": traceback.format_exc()[-2000:]}
    save()
    return state["pasos"][name]["estado"] == "ok"


def smoke_review() -> dict:
    """Revisa mask_check.txt y la memoria del smoke. Falla si la máscara o la memoria no son aceptables."""
    rd = ROOT / "artifacts" / "runs" / f"{RUN}_smoke"
    mc = (rd / "mask_check.txt").read_text(encoding="utf-8")
    blocks = [b for b in mc.split("===== ") if b.strip()]
    problems = []
    for b in blocks:
        head = b.splitlines()[0]
        target = b.split("----- OBJETIVO (lo único que aporta a la pérdida):", 1)[1].strip() if "----- OBJETIVO" in b else ""
        if not target:
            problems.append(f"{head}: sin objetivo")
        if "<|im_start|>system" in target or "<|im_start|>user" in target:
            problems.append(f"{head}: sistema/usuario dentro del objetivo")
        if not target.endswith("<|im_end|>"):
            problems.append(f"{head}: el objetivo no termina en <|im_end|>")
        if "[G" not in target and "asesor" not in target:
            problems.append(f"{head}: el objetivo no parece una respuesta de referencia (sin citas ni asesor)")
    log = [json.loads(l) for l in open(rd / "train_log.jsonl", encoding="utf-8") if l.strip()]
    res_mb = max((r.get("mem_reserved_mb") or 0) for r in log)
    peak_mb = max((r.get("mem_peak_mb") or 0) for r in log)
    if res_mb > MEM_LIMIT_MB:
        problems.append(f"memoria reservada {res_mb} MB > tope {MEM_LIMIT_MB:.0f} MB")
    losses = [r["loss"] for r in log if "loss" in r]
    return {"ok": not problems and bool(blocks), "ejemplos_revisados": len(blocks), "problemas": problems,
            "mem_reservada_max_mb": res_mb, "mem_pico_real_mb": peak_mb, "perdidas": losses}


def index_check() -> dict:
    sys.path.insert(0, str(ROOT / "src"))
    from common import load_corpus_chunks
    info_p = ROOT / "artifacts" / "chroma" / "index_info.json"
    corpus = [c["chunk_id"] for c in load_corpus_chunks()]
    idx = json.loads(info_p.read_text(encoding="utf-8")).get("chunk_ids", []) if info_p.exists() else []
    al_dia = sorted(idx) == sorted(corpus)
    res = {"fragmentos_corpus": len(corpus), "fragmentos_indice": len(idx), "al_dia": al_dia,
           "guias": sorted({c[:3] + c[3:6] for c in corpus})}
    if not al_dia:
        ok = run("03b_indice_build", [PY, "src/retrieval.py", "build", "--revision", E5_REV])
        idx = json.loads(info_p.read_text(encoding="utf-8")).get("chunk_ids", [])
        res.update(reconstruido=ok, fragmentos_indice=len(idx), al_dia=sorted(idx) == sorted(corpus))
    res["ok"] = res["al_dia"]
    return res


def main():
    save()
    smoke_ok = run("01_smoke", [PY, "src/train_qlora.py", "--config", CFG, "--smoke"]) and check("01b_smoke_revision", smoke_review)
    if smoke_ok:
        train_ok = run("02_train", [PY, "src/train_qlora.py", "--config", CFG])
        train_ok = train_ok and (ROOT / ADAPTER / "intentaug_base.json").exists()
    else:
        train_ok = False
        skip("02_train", "el smoke o la revisión de máscara/memoria fallaron: no se entrena (ver 01_smoke / 01b_smoke_revision)")
    idx_ok = check("03_indice", index_check)
    if train_ok and idx_ok:
        val_ok = run("04_val_retrieved", [PY, "src/evaluate.py", "--adapter", ADAPTER, "--split", "validation", "--evidence", "retrieved",
                                          "--mode", "dense", "--k", "6", "--name", "v3b_val_retrieved"])
    else:
        val_ok = False
        skip("04_val_retrieved", "requiere entrenamiento e índice al día")
    if train_ok:
        rob_ok = run("05_robustez", [PY, "src/evaluate.py", "--adapter", ADAPTER, "--split", "robustez", "--evidence", "gold",
                                     "--name", "v3b_robustez"])
    else:
        rob_ok = False
        skip("05_robustez", "requiere entrenamiento")
    if val_ok and rob_ok:
        run("06_val_gold_B", [PY, "src/evaluate.py", "--adapter", ADAPTER, "--split", "validation", "--evidence", "gold",
                              "--conditions", "B", "--name", "v3b_val_gold"])
    else:
        skip("06_val_gold_B", "solo se ejecuta si 04 y 05 terminaron bien")
    state["fin"] = dt.datetime.now().isoformat(timespec="seconds")
    save()
    print(json.dumps({k: v.get("estado") for k, v in state["pasos"].items()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
