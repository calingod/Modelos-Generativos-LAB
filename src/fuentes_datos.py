"""Fuentes externas de IntentAug (todas CC BY 4.0): verificación, canonización y resumen.

  python src/fuentes_datos.py            # todo (usa GPU solo para la similitud E5, si hay)

1. BANKING77 (PolyAI/banking77, inglés) vs BANKING77-es (c2d-usp/banking77-es-la):
   comprueba si los splits están alineados fila a fila (tamaño, coincidencia de rótulos, similitud
   E5 entre lenguas de cada par frente a pares desalineados y 30 filas al azar para lectura humana).
   Si lo están, escribe data/raw/banking77_es_canonico.csv (split, idx, frase_es, text_en, intent, cambiado).
2. Multi3NLU++ (uoe-nlp/multi3-nlu), español, dominio banking: tamaño, folds, intenciones, multi-intención.
3. MInDS-14 es-ES (PolyAI/minds14): solo columnas de texto del parquet (lectura por columnas con
   HfFileSystem: no se descarga la columna de audio). Se registra cuántos bytes se leyeron.

Salidas: data/sources/fuentes_reporte.json, data/sources/alineacion_muestra30.csv,
data/sources/multi3nlu_es_banking.jsonl, data/sources/minds14_es_transcripciones.csv.
Revisiones fijadas abajo; las licencias se leen de la ficha (card_data) de cada repositorio.
"""
from __future__ import annotations

import collections
import csv
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT  # noqa: E402

REV = {
    "PolyAI/banking77": "1846984189f2bc0ac51c6fc3a600fa9e1714e0c6",
    "c2d-usp/banking77-es-la": "11f2c4d028e7df4d5e8e6ad36977cf9bf10cb666",
    "uoe-nlp/multi3-nlu": "cde8e2537d7ac06212ef4b25df2cf3084f26ec0f",
    "PolyAI/minds14": "40ce77cb32a384e4d50a568e1ec39ac804019d33",
}
E5_REV = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
OUT = ROOT / "data" / "sources"
CANON = ROOT / "data" / "raw" / "banking77_es_canonico.csv"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s).lower().replace("_", " "))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", s).split())


def licenses() -> dict:
    from huggingface_hub import HfApi
    api = HfApi()
    out = {}
    for rid, rev in REV.items():
        info = api.dataset_info(rid, revision=rev)
        lic = (info.card_data or {}).get("license")
        out[rid] = {"revision": rev, "license_card": lic}
    return out


# --------------------------------------------------------------------------- 1. BANKING77
def banking77(report: dict):
    from datasets import load_dataset
    en = load_dataset("PolyAI/banking77", revision=REV["PolyAI/banking77"])
    es = load_dataset("c2d-usp/banking77-es-la", revision=REV["c2d-usp/banking77-es-la"])
    names = en["train"].features["label"].names
    r = {"tamanos": {sp: {"en": len(en[sp]), "es": len(es[sp])} for sp in en}}
    same_size = all(v["en"] == v["es"] for v in r["tamanos"].values())

    # a) rótulos: cada variante de rótulo español -> intención inglesa mayoritaria en las filas alineadas.
    #    Si las filas están alineadas, casi todas las filas de una variante comparten intención.
    rows = []
    for sp in ("train", "test"):
        for i in range(len(en[sp])):
            e, s = en[sp][i], es[sp][i]
            rows.append({"split": sp, "idx": i, "text_en": e["text"], "intent": names[e["label"]],
                         "frase_es": s["frase"], "rotulo_es": s["rotulo"], "cambiado": s["cambiado"]})
    by_var = collections.defaultdict(collections.Counter)
    for x in rows:
        by_var[norm(x["rotulo_es"])][x["intent"]] += 1
    maj = {v: c.most_common(1)[0][0] for v, c in by_var.items()}
    agree = sum(maj[norm(x["rotulo_es"])] == x["intent"] for x in rows) / len(rows)
    # b) control: la misma medida con las filas españolas permutadas al azar (desalineadas a propósito).
    #    No se usa un desplazamiento de 1 fila porque ambos datasets vienen agrupados por intención.
    perm = list(range(len(rows)))
    random.Random(13).shuffle(perm)
    shifted = [dict(x, rotulo_es=rows[perm[k]]["rotulo_es"]) for k, x in enumerate(rows)]
    by_var_s = collections.defaultdict(collections.Counter)
    for x in shifted:
        by_var_s[norm(x["rotulo_es"])][x["intent"]] += 1
    maj_s = {v: c.most_common(1)[0][0] for v, c in by_var_s.items()}
    agree_shift = sum(maj_s[norm(x["rotulo_es"])] == x["intent"] for x in shifted) / len(shifted)
    # c) cada intención inglesa: cuántas variantes españolas distintas la nombran (ruido de rótulo)
    var_per_intent = collections.Counter()
    for v, c in by_var.items():
        var_per_intent[c.most_common(1)[0][0]] += 1
    r["rotulos"] = {"variantes_rotulo_es": len(by_var),
                    "proporcion_filas_cuyo_rotulo_es_coincide_con_intent_en": round(agree, 4),
                    "control_permutado_al_azar": round(agree_shift, 4),
                    "variantes_por_intencion_max": var_per_intent.most_common(3)}

    # d) similitud semántica E5 entre lenguas: par alineado vs. par con una frase española al azar (misma permutación)
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer("intfloat/multilingual-e5-small", revision=E5_REV)
    E = m.encode([f"query: {x['text_en']}" for x in rows], normalize_embeddings=True, batch_size=256)
    S = m.encode([f"query: {x['frase_es']}" for x in rows], normalize_embeddings=True, batch_size=256)
    import numpy as np
    sim = (E * S).sum(1)
    sim_shift = (E * S[perm]).sum(1)
    r["similitud_e5"] = {"media_alineado": round(float(sim.mean()), 4), "media_permutado": round(float(sim_shift.mean()), 4),
                         "proporcion_alineado_mayor_que_permutado": round(float((sim > sim_shift).mean()), 4),
                         "p01_alineado": round(float(np.quantile(sim, 0.01)), 4)}
    low = sorted(range(len(rows)), key=lambda k: sim[k])[:10]
    r["similitud_e5"]["10_pares_menos_similares"] = [
        {"split": rows[k]["split"], "idx": rows[k]["idx"], "sim": round(float(sim[k]), 3),
         "en": rows[k]["text_en"], "es": rows[k]["frase_es"]} for k in low]

    # e) 30 filas al azar para lectura humana (semilla fija)
    rng = random.Random(77)
    sample = rng.sample(range(len(rows)), 30)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "alineacion_muestra30.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["split", "idx", "intent_en", "rotulo_es", "text_en", "frase_es", "sim_e5", "mismo_significado"])
        for k in sample:
            x = rows[k]
            w.writerow([x["split"], x["idx"], x["intent"], x["rotulo_es"], x["text_en"], x["frase_es"], round(float(sim[k]), 3), ""])
    r["muestra30"] = [{"split": rows[k]["split"], "idx": rows[k]["idx"], "intent": rows[k]["intent"],
                       "en": rows[k]["text_en"], "es": rows[k]["frase_es"], "sim": round(float(sim[k]), 3)} for k in sample]

    aligned = same_size and agree > 0.95 and r["similitud_e5"]["proporcion_alineado_mayor_que_permutado"] > 0.95
    r["alineado"] = aligned
    if aligned:
        with open(CANON, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["split", "idx", "frase_es", "text_en", "intent", "cambiado"])
            for x in rows:
                w.writerow([x["split"], x["idx"], x["frase_es"], x["text_en"], x["intent"], x["cambiado"]])
        r["canonico_csv"] = str(CANON.relative_to(ROOT))
        r["n_por_intent"] = {sp: dict(sorted(collections.Counter(x["intent"] for x in rows if x["split"] == sp).items()))
                             for sp in ("train", "test")}
    report["banking77"] = r


# --------------------------------------------------------------------------- 2. Multi3NLU++
def multi3(report: dict):
    from huggingface_hub import HfApi, hf_hub_download
    rid, rev = "uoe-nlp/multi3-nlu", REV["uoe-nlp/multi3-nlu"]
    files = sorted(f for f in HfApi().list_repo_files(rid, repo_type="dataset", revision=rev)
                   if f.startswith("spanish/banking/") and f.endswith(".json"))
    by_uid, fold_sizes = {}, {}
    for fn in files:
        d = json.load(open(hf_hub_download(rid, fn, repo_type="dataset", revision=rev), encoding="utf-8"))
        fold_sizes[Path(fn).stem] = len(d)
        for x in d:
            by_uid.setdefault(x["uid"], dict(x, fold=Path(fn).stem, intents=x.get("intents") or []))
    recs = list(by_uid.values())
    ic = collections.Counter(i for x in recs for i in x["intents"])
    nint = collections.Counter(len(x["intents"]) for x in recs)
    from collections import OrderedDict
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "multi3nlu_es_banking.jsonl", "w", encoding="utf-8") as f:
        for x in sorted(recs, key=lambda x: int(x["uid"].split("_")[1])):
            f.write(json.dumps(OrderedDict((k, x[k]) for k in ("uid", "fold", "text", "intents")), ensure_ascii=False) + "\n")
    report["multi3nlu"] = {
        "archivos": len(files), "folds": fold_sizes, "suma_filas_folds": sum(fold_sizes.values()),
        "frases_unicas_uid": len(recs),
        "splits": "sin train/test oficiales: 20 folds disjuntos para validación cruzada",
        "n_intenciones": len(ic), "intenciones": dict(ic.most_common()),
        "distribucion_n_intenciones": dict(sorted(nint.items())),
        "frases_2_o_mas_intenciones": sum(v for k, v in nint.items() if k >= 2),
        "frases_sin_intencion": nint.get(0, 0),
    }


# --------------------------------------------------------------------------- 3. MInDS-14
class _Counting:
    """Envuelve un archivo remoto y cuenta los bytes realmente leídos."""

    def __init__(self, f):
        self.f, self.n = f, 0

    def read(self, n=-1):
        b = self.f.read(n)
        self.n += len(b)
        return b

    def __getattr__(self, a):
        return getattr(self.f, a)


def minds14(report: dict):
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem()
    path = f"datasets/PolyAI/minds14@{REV['PolyAI/minds14']}/es-ES/train-00000-of-00001.parquet"
    size = fs.info(path)["size"]
    with fs.open(path, "rb", block_size=256 * 1024, cache_type="none") as raw:
        f = _Counting(raw)
        pf = pq.ParquetFile(f)
        cols = [c for c in pf.schema_arrow.names if c != "audio"]
        t = pf.read(columns=cols)
        meta = pf.schema_arrow.field("intent_class").metadata
    names = None
    try:
        hf = json.loads(pf.metadata.metadata[b"huggingface"])
        names = hf["info"]["features"]["intent_class"]["names"]
    except Exception:  # noqa: BLE001
        pass
    rows = t.to_pylist()
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "minds14_es_transcripciones.csv", "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo)
        w.writerow(["path", "transcription", "english_transcription", "intent"])
        for x in rows:
            w.writerow([x.get("path"), x["transcription"], x["english_transcription"],
                        names[x["intent_class"]] if names else x["intent_class"]])
    report["minds14"] = {"obtenido": True, "metodo": "lectura por columnas del parquet (sin columna audio)",
                         "columnas_leidas": cols, "parquet_bytes": size, "bytes_leidos": f.n,
                         "filas": len(rows), "intenciones": dict(collections.Counter(
                             names[x["intent_class"]] if names else x["intent_class"] for x in rows).most_common())}


def main():
    report = {"licencias": licenses()}
    multi3(report)
    try:
        minds14(report)
    except Exception as e:  # noqa: BLE001
        report["minds14"] = {"obtenido": False, "error": f"{type(e).__name__}: {e}"}
    banking77(report)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fuentes_reporte.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    b = report["banking77"]
    print("licencias:", {k: v["license_card"] for k, v in report["licencias"].items()})
    print("BANKING77 alineado:", b["alineado"], b["tamanos"], b["rotulos"]["proporcion_filas_cuyo_rotulo_es_coincide_con_intent_en"],
          b["rotulos"]["control_permutado_al_azar"], {k: v for k, v in b["similitud_e5"].items() if k != "10_pares_menos_similares"})
    m = report["multi3nlu"]
    print("Multi3NLU++ es/banking:", m["frases_unicas_uid"], "frases,", m["n_intenciones"], "intenciones,",
          m["frases_2_o_mas_intenciones"], "con 2+")
    print("MInDS-14:", {k: v for k, v in report["minds14"].items() if k != "intenciones"})


if __name__ == "__main__":
    main()
