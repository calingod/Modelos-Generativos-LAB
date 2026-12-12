"""Ajuste de k y del modo del buscador (12-12-2026). NO usa data/processed/test.jsonl.

  .\\.venv\\Scripts\\python.exe artifacts/evaluation/retrieval_k/comparar_k.py

Conjuntos:
  - 760 frases del split test de BANKING77-es (las mismas de retrieval_intents_v2/frases_usadas.csv; excluidas del test
    del dataset): acierto de guía, guía en top-1, recall de sección y secciones completas, global y por familia.
  - validation (data/processed/validation.jsonl): recall del gold, recuperación completa, por tipo de caso y desglose de
    combinados (recall, completas, las dos guías presentes).
  - casos de control (data/control/casos_demo.jsonl): recall del gold y gold mínimo, con la política de historial.
Longitud del prompt: tokens de Qwen del prompt completo (sistema + evidencia + historial + consulta) con la evidencia
recuperada de validation, y prompt + respuesta de referencia (= longitud de entrenamiento, límite max_length 1536).
Modos: dense (E5), hybrid (BM25 + E5, RRF), multi (E5 por cláusula, ≥ 2 por cláusula) y multi_hybrid (hybrid por
cláusula); k = 4, 6, 8, 10; con y sin anclas de seguridad (G04-v1-002 ante datos sensibles, G05-v2-003 ante temas fuera de
cobertura). Historial: política «seguimiento» (solo afecta a los casos de control; validation no tiene historial).
"""
import collections
import csv
import json
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
from common import build_messages, read_jsonl  # noqa: E402
from retrieval import Retriever  # noqa: E402

OUT = ROOT / "artifacts" / "evaluation" / "retrieval_k"
MODES, KS = ["dense", "hybrid", "multi", "multi_hybrid"], [4, 6, 8, 10]
ANCLAS = [False, True]
QWEN, QWEN_REV, MAX_LENGTH, MAX_NEW = "Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306", 1536, 512

imap = {r["intent"]: r for r in csv.DictReader(open(ROOT / "data" / "ontology" / "intents_map.csv", encoding="utf-8"))}
canon = {int(r["idx"]): r for r in csv.DictReader(open(ROOT / "data" / "raw" / "banking77_es_canonico.csv", encoding="utf-8"))
         if r["split"] == "test"}
frases = []
for row in csv.DictReader(open(ROOT / "artifacts" / "evaluation" / "retrieval_intents_v2" / "frases_usadas.csv", encoding="utf-8")):
    r, it = canon[int(row["idx"])], row["intent"]
    frases.append({"frase": r["frase_es"], "intent": it, "familia": imap[it]["familia"], "gold_guia": imap[it]["guia_id"],
                   "gold_secciones": set(imap[it]["secciones"].split(";"))})
val = read_jsonl(ROOT / "data" / "processed" / "validation.jsonl")
ctrl = read_jsonl(ROOT / "data" / "control" / "casos_demo.jsonl")

from transformers import AutoTokenizer  # noqa: E402
tok = AutoTokenizer.from_pretrained(QWEN, revision=QWEN_REV)


def ntok(msgs, gen=True):
    # transformers 5: apply_chat_template(tokenize=True) devuelve un dict; se cuenta el texto renderizado
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=gen)
    return len(tok(text, add_special_tokens=False)["input_ids"])


R = Retriever()
res = {"n_frases": len(frases), "n_validation": len(val), "n_control": len(ctrl), "configs": {}}
detalle = []
for mode, k, anc in [(m, k, a) for a in ANCLAS for m in MODES for k in KS]:
    if True:
        name = f"{mode}_k{k}{'_anclas' if anc else ''}"
        # 760 frases
        rows = []
        for x in frases:
            ids = [c["chunk_id"] for c in R.search(x["frase"], k=k, mode=mode, anclas=anc)]
            docs = list(dict.fromkeys(i.split("-")[0] for i in ids))
            rows.append({"familia": x["familia"], "acierto_guia": x["gold_guia"] in docs, "top1": bool(docs) and docs[0] == x["gold_guia"],
                         "recall_seccion": len(x["gold_secciones"] & set(ids)) / len(x["gold_secciones"]),
                         "completa": x["gold_secciones"] <= set(ids)})

        def agg(rs):
            n = len(rs)
            return {"n": n, **{m: round(sum(r[m] for r in rs) / n, 3) for m in ("acierto_guia", "top1", "recall_seccion", "completa")}}
        fam = collections.defaultdict(list)
        for r in rows:
            fam[r["familia"]].append(r)
        # validation
        vrows = []
        for r in val:
            ctx = R.search(r["query"], r.get("history"), k=k, mode=mode, anclas=anc)
            ids = [c["chunk_id"] for c in ctx]
            gold = set(r.get("gold_chunk_ids") or [])
            rr = dict(r, contexts=ctx)
            p = ntok(build_messages(rr, include_target=False))
            full = ntok(build_messages(rr, include_target=True), gen=False)
            gguias = {g.split("-")[0] for g in gold}
            vrows.append({"id": r["id"], "tipo": r["tipo_caso"], "recall": len(gold & set(ids)) / len(gold) if gold else None,
                          "completa": gold <= set(ids) if gold else None,
                          "guias_todas": gguias <= {i.split("-")[0] for i in ids} if gold else None,
                          "prompt_tokens": p, "prompt_mas_referencia": full, "got": ids})
            detalle.append({"config": name, "conjunto": "validation", "id": r["id"], "got": ids, "gold": sorted(gold)})

        def vagg(rs):
            rs2 = [x for x in rs if x["recall"] is not None]
            if not rs2:
                return {"n": 0}
            return {"n": len(rs2), "recall": round(sum(x["recall"] for x in rs2) / len(rs2), 3),
                    "completa": round(sum(x["completa"] for x in rs2) / len(rs2), 3),
                    "guias_todas": round(sum(x["guias_todas"] for x in rs2) / len(rs2), 3)}
        por_tipo = collections.defaultdict(list)
        for x in vrows:
            por_tipo[x["tipo"]].append(x)
        # control
        crow = []
        for c in ctrl:
            ids = [x["chunk_id"] for x in R.search(c["query"], c.get("history"), k=k, mode=mode, anclas=anc)]
            gold, gmin = set(c["gold_chunk_ids"]), set(c["gold_minimo"])
            crow.append({"id": c["id"], "recall": len(gold & set(ids)) / len(gold), "minimo_ok": gmin <= set(ids) if gmin else None, "got": ids})
        pt = [x["prompt_tokens"] for x in vrows]
        pf = [x["prompt_mas_referencia"] for x in vrows]
        res["configs"][name] = {
            "mode": mode, "k": k, "anclas": anc,
            "frases760": {"global": agg(rows), "por_familia": {f: agg(v) for f, v in sorted(fam.items())}},
            "validation": {"global": vagg(vrows), "por_tipo": {t: vagg(v) for t, v in sorted(por_tipo.items())}},
            "control": {"recall_medio": round(sum(x["recall"] for x in crow) / len(crow), 3),
                        "gold_minimo_ok": sum(bool(x["minimo_ok"]) for x in crow if x["minimo_ok"] is not None),
                        "n_con_minimo": sum(x["minimo_ok"] is not None for x in crow), "casos": crow},
            "tokens_validation": {"prompt_media": round(sum(pt) / len(pt), 1), "prompt_max": max(pt),
                                  "prompt_mas_referencia_max": max(pf), "excede_max_length": sum(v > MAX_LENGTH for v in pf),
                                  "prompt_mas_512_max": max(pt) + MAX_NEW},
        }
        c = res["configs"][name]
        print(f"{name}: 760 guía {c['frases760']['global']['acierto_guia']} sección {c['frases760']['global']['recall_seccion']} | "
              f"val recall {c['validation']['global']['recall']} comb {c['validation']['por_tipo'].get('combinado_concatenado', {}).get('recall')} | "
              f"control mín {c['control']['gold_minimo_ok']}/{c['control']['n_con_minimo']} | prompt {c['tokens_validation']['prompt_media']} "
              f"(máx {c['tokens_validation']['prompt_max']}, +ref máx {c['tokens_validation']['prompt_mas_referencia_max']})", flush=True)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
with open(OUT / "detalle_validation.jsonl", "w", encoding="utf-8") as f:
    for d in detalle:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")

# tabla resumen en Markdown
L = ["| Config | 760: guía | 760: sección | 760: completas | Val: recall | Val: completas | Combinados: recall / completas / ambas guías | Control: gold mín. | Control: recall | Prompt medio (máx) | Prompt + ref. máx |",
     "|---|---|---|---|---|---|---|---|---|---|---|"]
for name, c in res["configs"].items():
    f7, vg, cb = c["frases760"]["global"], c["validation"]["global"], c["validation"]["por_tipo"].get("combinado_concatenado", {})
    L.append(f"| {name} | {f7['acierto_guia']} | {f7['recall_seccion']} | {f7['completa']} | {vg['recall']} | {vg['completa']} | "
             f"{cb.get('recall')} / {cb.get('completa')} / {cb.get('guias_todas')} | {c['control']['gold_minimo_ok']}/{c['control']['n_con_minimo']} | "
             f"{c['control']['recall_medio']} | {c['tokens_validation']['prompt_media']} ({c['tokens_validation']['prompt_max']}) | "
             f"{c['tokens_validation']['prompt_mas_referencia_max']} |")
fams = sorted(next(iter(res["configs"].values()))["frases760"]["por_familia"])
L += ["", "Recall de sección por familia (760 frases):", "", "| Config | " + " | ".join(fams) + " |", "|---|" + "---|" * len(fams)]
for name, c in res["configs"].items():
    L.append(f"| {name} | " + " | ".join(str(c["frases760"]["por_familia"][f]["recall_seccion"]) for f in fams) + " |")
L += ["", "Acierto de guía por familia (760 frases):", "", "| Config | " + " | ".join(fams) + " |", "|---|" + "---|" * len(fams)]
for name, c in res["configs"].items():
    L.append(f"| {name} | " + " | ".join(str(c["frases760"]["por_familia"][f]["acierto_guia"]) for f in fams) + " |")
(OUT / "tabla.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
