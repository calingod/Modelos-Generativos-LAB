"""Benchmark de velocidad de generación de Qwen base (sin adaptador): NF4 4 bits vs bf16.

Cada caso corre en un subproceso nuevo (memoria limpia, sin entrenamiento previo). Por caso:
1 generación de calentamiento + N medidas con el mismo prompt (registro de validación),
greedy, max_new_tokens=128. Se usan load_model() y generate() de src/inference.py tal cual.
nvidia-smi se muestrea en un hilo durante cada generación medida; en Windows (WDDM) no
reporta memoria por proceso, así que se registra la memoria total usada y la base previa.

  python tests/bench_generation.py                 # ambos casos -> artifacts/runs/bench_generation.json
  python tests/bench_generation.py --case nf4      # (interno) un solo caso, imprime JSON
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"


def smi_used_mb() -> int | None:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10).stdout
        return int(out.strip().splitlines()[0])
    except Exception:
        return None


class SmiSampler(threading.Thread):
    def __init__(self, interval: float = 0.25):
        super().__init__(daemon=True)
        self.interval, self.samples, self._halt = interval, [], threading.Event()

    def run(self):
        while not self._halt.is_set():
            v = smi_used_mb()
            if v is not None:
                self.samples.append(v)
            time.sleep(self.interval)

    def stop(self):
        self._halt.set()
        self.join()
        return max(self.samples) if self.samples else None


def run_case(case: str, record_idx: int, n_runs: int, max_new_tokens: int) -> dict:
    import torch
    from common import build_messages, read_jsonl
    from inference import generate, load_model

    baseline = smi_used_mb()
    rec = read_jsonl(ROOT / "data" / "processed" / "validation.jsonl")[record_idx]
    msgs = build_messages(rec, include_target=False)
    t0 = time.perf_counter()
    model, tok = load_model(MODEL, REVISION, adapter=None, quantize=(case == "nf4"), compute_dtype="auto")
    load_s = time.perf_counter() - t0
    after_load = smi_used_mb()
    weights_mb = round(torch.cuda.memory_allocated() / 2**20, 1)

    warm = generate(model, tok, msgs, max_new_tokens=max_new_tokens)
    runs = []
    for _ in range(n_runs):
        s = SmiSampler()
        s.start()
        g = generate(model, tok, msgs, max_new_tokens=max_new_tokens)
        g["smi_used_max_mb"] = s.stop()
        dec = g["total_s"] - g["ttft_s"]
        g["tok_s_total"] = round(g["new_tokens"] / g["total_s"], 2)
        g["tok_s_decode"] = round((g["new_tokens"] - 1) / dec, 2) if dec > 0 and g["new_tokens"] > 1 else None
        runs.append(g)

    def med(k):
        vals = [r[k] for r in runs if r[k] is not None]
        return round(statistics.median(vals), 4) if vals else None

    return {
        "case": case, "record_id": rec["id"], "prompt_tokens": runs[0]["prompt_tokens"],
        "dtype": str(next(model.parameters()).dtype), "load_s": round(load_s, 1),
        "weights_alloc_mb": weights_mb, "smi_baseline_mb": baseline, "smi_after_load_mb": after_load,
        "warmup": {k: warm[k] for k in ("new_tokens", "ttft_s", "total_s")},
        "median": {k: med(k) for k in ("new_tokens", "ttft_s", "total_s", "tok_s_total", "tok_s_decode", "peak_mem_mb", "smi_used_max_mb")},
        "runs": [{k: v for k, v in r.items() if k != "text"} for r in runs],
        "text": runs[0]["text"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", choices=["nf4", "bf16"], default=None)
    ap.add_argument("--record", type=int, default=0, help="índice del registro de validación")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--max-new-tokens", type=int, default=128)
    ap.add_argument("--out", default=str(ROOT / "artifacts" / "runs" / "bench_generation.json"))
    a = ap.parse_args()

    if a.case:
        res = run_case(a.case, a.record, a.runs, a.max_new_tokens)
        print("BENCH_JSON " + json.dumps(res, ensure_ascii=False))
        return

    import importlib.metadata as md
    import torch
    results = {"created_at": dt.datetime.now().isoformat(timespec="seconds"), "model": MODEL, "revision": REVISION,
               "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
               "packages": {p: md.version(p) for p in ("torch", "transformers", "bitsandbytes", "peft")},
               "settings": {"max_new_tokens": a.max_new_tokens, "greedy": True, "warmup": 1, "runs": a.runs,
                            "record_index": a.record, "adapter": None}, "cases": {}}
    for case in ("nf4", "bf16"):
        p = subprocess.run([sys.executable, __file__, "--case", case, "--record", str(a.record), "--runs", str(a.runs),
                            "--max-new-tokens", str(a.max_new_tokens)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
        line = next((l for l in p.stdout.splitlines() if l.startswith("BENCH_JSON ")), None)
        if line is None:
            print(p.stdout[-3000:], p.stderr[-3000:])
            raise SystemExit(f"falló el caso {case} (código {p.returncode})")
        results["cases"][case] = json.loads(line[len("BENCH_JSON "):])
        m = results["cases"][case]["median"]
        print(f"{case}: {m['tok_s_total']} tok/s (decode {m['tok_s_decode']}), TTFT {m['ttft_s']} s, "
              f"pico asignado {m['peak_mem_mb']} MB, nvidia-smi máx {m['smi_used_max_mb']} MB")
    Path(a.out).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"-> {a.out}")


if __name__ == "__main__":
    main()
