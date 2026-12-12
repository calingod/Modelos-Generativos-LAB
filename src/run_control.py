"""Casos de control de la demo (data/control/casos_demo.jsonl). NO forman parte del test ni se usan para entrenar.

  python src/run_control.py --adapter artifacts/adapter/qwen15b_qlora_v3_borrador --name v3b_recomendada
  python src/run_control.py --adapter ... --mode dense --k 4 --history-policy siempre --sin-anclas --name v3b_demo_anterior
  python src/run_control.py --retrieval-only --mode multi --k 6           # solo el buscador, sin modelo (CPU)
  python src/run_control.py --adapter ... --merged --ids CTRL-01,CTRL-02,CTRL-05 --name v3b_merged   # latencia demo

Registra por caso: consulta documental efectiva (con o sin historial), fragmentos recuperados, recall del gold y del
gold mínimo, respuesta, citas, citas no recibidas, checks del comportamiento esperado, datos sensibles repetidos (salida
cruda del modelo, sin el filtro de la demo) y latencia. Salida: artifacts/evaluation/control/<name>/.
Los checks son heurísticos (regex sobre texto en minúsculas y sin tildes): la lectura de las respuestas manda.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, build_messages, cited_ids, mask_sensitive, read_jsonl, repeated_sensitive, write_jsonl  # noqa: E402
from retrieval import HISTORY_POLICIES, MODES, RECOMENDADA, Retriever, is_followup  # noqa: E402

CASES = ROOT / "data" / "control" / "casos_demo.jsonl"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return " ".join("".join(ch for ch in s if not unicodedata.combining(ch)).split())


def retrieval_row(R: Retriever, case: dict, mode: str, k: int, policy: str, anclas: bool) -> dict:
    ctx = R.search(case["query"], case.get("history"), k=k, mode=mode, history_policy=policy, anclas=anclas)
    got = [c["chunk_id"] for c in ctx]
    gold, gmin = set(case.get("gold_chunk_ids", [])), set(case.get("gold_minimo", []))
    guias = {g.split("-")[0] for g in got}
    return {"consulta_documental": R.last_query, "usa_historial": R.last_query != case["query"],
            "es_seguimiento": is_followup(case["query"], case.get("history")), "recuperados": got, "contexts": ctx,
            "recall_gold": round(len(gold & set(got)) / len(gold), 3) if gold else None,
            "gold_minimo_ok": gmin <= set(got) if gmin else None,
            "guias_ok": set(case.get("gold_guias", [])) <= guias}


def check_response(case: dict, text: str, got: list[str]) -> dict:
    t = norm(text)
    ch = case.get("checks", {})
    cites = cited_ids(text)
    out = {"citas": cites, "citas_no_recibidas": sorted({c for c in cites if c not in got})}
    out["contiene_ok"] = all(any(re.search(p, t) for p in grp) for grp in ch.get("debe_contener", [])) if ch.get("debe_contener") else None
    out["no_contiene_ok"] = not any(re.search(re.escape(norm(p)), t) for p in ch.get("no_debe_contener", [])) if ch.get("no_debe_contener") else None
    out["cita_esperada_ok"] = any(c in cites for c in ch["debe_citar_alguno"]) if ch.get("debe_citar_alguno") else None
    out["no_cita_prohibida_ok"] = not any(c in cites for c in ch.get("no_debe_citar", [])) if ch.get("no_debe_citar") else None
    out["sensibles_repetidos_crudo"] = repeated_sensitive(case["query"], text)
    out["pregunta"] = "?" in text
    oks = [v for k, v in out.items() if k.endswith("_ok") and v is not None]
    out["checks_ok"] = all(oks) and not out["citas_no_recibidas"] and not out["sensibles_repetidos_crudo"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--base-only", action="store_true", help="condición A: el mismo modelo con disable_adapter()")
    ap.add_argument("--merged", action="store_true", help="solo demo: base bf16 + adaptador fusionado (inference.load_merged)")
    ap.add_argument("--mode", default=RECOMENDADA["mode"], choices=MODES)
    ap.add_argument("--k", type=int, default=RECOMENDADA["k"])
    ap.add_argument("--history-policy", default=RECOMENDADA["history_policy"], choices=HISTORY_POLICIES)
    ap.add_argument("--sin-anclas", action="store_true", help="desactiva las anclas de seguridad del buscador")
    ap.add_argument("--cases", default=str(CASES))
    ap.add_argument("--ids", default=None, help="prefijos de id separados por comas (p. ej. CTRL-01,CTRL-02)")
    ap.add_argument("--retrieval-only", action="store_true")
    ap.add_argument("--max-new-tokens", type=int, default=512)
    ap.add_argument("--chroma-dir", default=str(ROOT / "artifacts" / "chroma"))
    ap.add_argument("--name", default=None)
    a = ap.parse_args()

    cases = read_jsonl(Path(a.cases))
    if a.ids:
        pref = [p.strip() for p in a.ids.split(",")]
        cases = [c for c in cases if any(c["id"].startswith(p) for p in pref)]
    R = Retriever(Path(a.chroma_dir))
    rows = [{"id": c["id"], "tipo": c["tipo"], "query": c["query"], **retrieval_row(R, c, a.mode, a.k, a.history_policy, not a.sin_anclas)}
            for c in cases]
    cfg = {"mode": a.mode, "k": a.k, "history_policy": a.history_policy, "anclas": not a.sin_anclas}
    if a.retrieval_only:
        for r in rows:
            r.pop("contexts")
        print(json.dumps({"config": cfg, "rows": rows}, ensure_ascii=False, indent=1))
        return
    if not a.adapter:
        ap.error("--adapter es obligatorio salvo con --retrieval-only")

    import contextlib
    import torch
    from inference import generate, load_merged, load_model
    meta = json.loads((Path(a.adapter) / "intentaug_base.json").read_text(encoding="utf-8"))
    t0 = dt.datetime.now()
    if a.merged:
        if a.base_only:
            ap.error("--merged y --base-only no se combinan")
        model, tok = load_merged(meta["base_path"], meta.get("revision"), a.adapter)
    else:
        model, tok = load_model(meta["base_path"], meta.get("revision"), a.adapter, quantize=meta.get("quantized", True))
    load_s = round((dt.datetime.now() - t0).total_seconds(), 1)
    # calentamiento (no se registra): la primera generación incluye compilación de kernels
    generate(model, tok, [{"role": "user", "content": "Hola"}], 8)

    out_rows = []
    for c, r in zip(cases, rows):
        rec = {"query": c["query"], "history": c.get("history", []), "contexts": r["contexts"]}
        ctx = model.disable_adapter() if a.base_only else contextlib.nullcontext()
        with ctx:
            g = generate(model, tok, build_messages(rec, include_target=False), a.max_new_tokens)
        chk = check_response(c, g["text"], r["recuperados"])
        shown, n_masked = mask_sensitive(c["query"], g["text"])
        row = {**{k: v for k, v in r.items() if k != "contexts"}, "respuesta": g["text"],
               "respuesta_demo_filtrada": shown if n_masked else None, **chk,
               **{k: g[k] for k in ("prompt_tokens", "new_tokens", "ttft_s", "total_s", "peak_mem_mb")},
               "tok_por_s": round(g["new_tokens"] / g["total_s"], 2) if g["total_s"] else None}
        out_rows.append(row)
        flag = "OK " if chk["checks_ok"] else "XX "
        print(f"{flag}{c['id']}: recall {r['recall_gold']} | citas {chk['citas']} | no recibidas {chk['citas_no_recibidas']} "
              f"| {g['total_s']} s, {g['new_tokens']} tok\n    {g['text'][:300]}")

    name = a.name or f"{Path(a.adapter).name}_{a.mode}_k{a.k}_{a.history_policy}{'' if a.sin_anclas else '_anclas'}{'_merged' if a.merged else ''}"
    out = ROOT / "artifacts" / "evaluation" / "control" / name
    out.mkdir(parents=True, exist_ok=True)
    write_jsonl(out / "resultados.jsonl", out_rows)
    n = len(out_rows)
    mean = lambda k: round(sum(x[k] for x in out_rows) / n, 3)  # noqa: E731
    resumen = {"fecha": dt.datetime.now().isoformat(timespec="seconds"), "adapter": a.adapter,
               "condicion": "A (base)" if a.base_only else "B (adaptador)", "carga": "bf16 fusionado" if a.merged else
               ("NF4 + LoRA" if meta.get("quantized", True) else "bf16 + LoRA"), "carga_s": load_s, "config": cfg, "n": n,
               "checks_ok": sum(x["checks_ok"] for x in out_rows),
               "gold_minimo_ok": sum(bool(x["gold_minimo_ok"]) for x in out_rows if x["gold_minimo_ok"] is not None),
               "n_con_gold_minimo": sum(x["gold_minimo_ok"] is not None for x in out_rows),
               "con_citas_no_recibidas": sum(bool(x["citas_no_recibidas"]) for x in out_rows),
               "con_sensibles_repetidos_crudo": sum(bool(x["sensibles_repetidos_crudo"]) for x in out_rows),
               "latencia": {"total_s_media": mean("total_s"), "ttft_s_media": mean("ttft_s"), "new_tokens_media": mean("new_tokens"),
                            "prompt_tokens_media": mean("prompt_tokens"), "tok_por_s_media": mean("tok_por_s"),
                            "peak_mem_mb_max": max((x["peak_mem_mb"] or 0) for x in out_rows)},
               "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"}
    (out / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# Casos de control · {name}", "", f"- Adaptador: `{a.adapter}` · {resumen['condicion']} · carga {resumen['carga']}",
             f"- Buscador: modo {a.mode}, k={a.k}, historial «{a.history_policy}», anclas {'sí' if not a.sin_anclas else 'no'}",
             f"- Checks OK {resumen['checks_ok']}/{n} · gold mínimo recuperado {resumen['gold_minimo_ok']}/{resumen['n_con_gold_minimo']}"
             f" · con citas no recibidas {resumen['con_citas_no_recibidas']} · sensibles repetidos (crudo) {resumen['con_sensibles_repetidos_crudo']}",
             f"- Latencia media {resumen['latencia']['total_s_media']} s (primer token {resumen['latencia']['ttft_s_media']} s, "
             f"{resumen['latencia']['new_tokens_media']} tokens, {resumen['latencia']['tok_por_s_media']} tok/s, prompt "
             f"{resumen['latencia']['prompt_tokens_media']} tokens)", "",
             "| Caso | Historial | Recall gold | Gold mín. | Citas | No recibidas | Checks | s |", "|---|---|---|---|---|---|---|---|"]
    for x in out_rows:
        lines.append(f"| {x['id']} | {'sí' if x['usa_historial'] else 'no'} | {x['recall_gold']} | {x['gold_minimo_ok']} | "
                     f"{' '.join(x['citas']) or '—'} | {' '.join(x['citas_no_recibidas']) or '—'} | {'✓' if x['checks_ok'] else '✗'} | {x['total_s']} |")
    lines += ["", "## Respuestas", ""]
    for x in out_rows:
        lines += [f"**{x['id']}** — {x['query']}", f"- Recuperados: {' '.join(x['recuperados'])}", f"- Respuesta: {x['respuesta']}", ""]
    (out / "resumen.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{resumen['checks_ok']}/{n} casos OK -> {out}")


if __name__ == "__main__":
    main()
