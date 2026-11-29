"""Genera data/corpus/REVISION_GUIAS.md (hoja de revisión humana de las guías) a partir del corpus y de la ontología.

  python src/build_revision_guias.py

ATENCIÓN: sobrescribe la hoja. Si los revisores ya marcaron casillas, copie antes la hoja a data/archive/corpus/.
"""
from __future__ import annotations

import collections
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_corpus_chunks  # noqa: E402

OUT = ROOT / "data" / "corpus" / "REVISION_GUIAS.md"


def main():
    if OUT.exists() and "[x]" in OUT.read_text(encoding="utf-8").lower():
        raise SystemExit(f"{OUT} tiene casillas marcadas: archívela antes de regenerar.")
    ch = load_corpus_chunks()
    imap = list(csv.DictReader(open(ROOT / "data" / "ontology" / "intents_map.csv", encoding="utf-8")))
    archived = sorted(p.name for p in (ROOT / "data" / "archive" / "corpus").glob("*.md"))
    by_sec = collections.defaultdict(list)
    for r in imap:
        for s in filter(None, r["secciones"].split(";")):
            by_sec[s].append(r["intent"] + ("" if r["en_alcance"] == "sí" else " (fuera de alcance)"))
    docs = list(dict.fromkeys((c["document_id"], c["version"], c["title"], c["file"]) for c in ch))
    nsec = collections.Counter(c["document_id"] for c in ch)
    L = ["# Hoja de revisión de guías (corpus v2 ajustado, 28-11-2026)", "",
         "Archivo de trabajo para los revisores humanos. **No es una guía**: no tiene front matter con `document_id`, así que",
         "`load_corpus_chunks()` lo ignora y no se indexa. Se genera con `python src/build_revision_guias.py`.", "",
         "Cómo usarla: dos revisores marcan cada casilla por separado y firman al final de cada guía; lo que haya que corregir se anota",
         "bajo la sección. **Regla de versiones:** toda guía cuyo texto cambie pasa a la versión siguiente y la anterior se mueve a",
         "`data/archive/corpus/`. Después se reconstruye el índice, se regenera `intents_map.csv` (`src/build_ontology.py`) y se repite",
         "`artifacts/evaluation/retrieval_intents_v2/evaluar_buscador.py`.", "",
         "## Guías indexadas", "", "| Guía | Versión | Archivo | Secciones |", "|---|---|---|---|"]
    L += [f"| {d} · {t} | {v} | `{f}` | {nsec[d]} |" for d, v, t, f in docs]
    L += ["", "Versiones anteriores archivadas (no se indexan): " + ", ".join(f"`{a}`" for a in archived), "",
          "## Lista de verificación (aplicar a cada sección)", "",
          "- [ ] Coherente con G04 (canales: app FinAndes Demo, Línea de Atención 24 horas, agencias; datos que nunca se piden).",
          "- [ ] Coherente con G05-v2 (el asistente solo orienta; no ejecuta ni consulta nada; temas fuera de cobertura coinciden, incluidos cheques).",
          "- [ ] Sin contradicciones entre guías (plazos, montos, rutas de menú, nombres de reclamos). Cruces a revisar: 5 a 7 días hábiles (G01, G08, G09, G10); "
          "15 días hábiles (G02, G10, G14); 48 horas (G02); 2 días hábiles (G03, G15); horarios de transferencias (G03, G07); comisión 2.5 % (G11, G14); "
          "tarifa por retiro en el extranjero (G06, G14); cheques no aceptados (G05, G13); Apple Pay/Google Pay solo para pagar (G12, G13).",
          "- [ ] Plazos, montos, comisiones y límites plausibles y claramente ficticios (en S/).",
          "- [ ] Lenguaje claro, frases cortas, sección autosuficiente (se entiende sin leer las demás).",
          "- [ ] Nunca pide PIN, clave, códigos de verificación, CVV ni número completo de tarjeta.",
          "- [ ] Nada suena a un banco real ni cita normas o regulaciones reales. Marcas permitidas por decisión del equipo: Apple Pay y Google Pay, solo como medios de pago.",
          "- [ ] Cada intención en alcance de `data/ontology/intents_map.csv` está cubierta por al menos una sección (ver «Intenciones» y la tabla final).", ""]
    cur = None
    for c in ch:
        if c["document_id"] != cur:
            if cur:
                L += ["", "Revisor 1: ____________  Revisor 2: ____________  Fecha: ________", ""]
            cur = c["document_id"]
            L += [f"## {cur} · {c['title']} (`{c['file']}`, {c['version']})", "",
                  "- [ ] Guía completa revisada (front matter, título, orden de secciones)", ""]
        ints = ", ".join(by_sec.get(c["chunk_id"], [])) or "— (sección de contexto: alcance, seguridad o límites)"
        L += [f"- [ ] **{c['chunk_id']}** · {c['section']}  ", f"  Intenciones: {ints}  ", "  Observaciones: "]
    L += ["", "Revisor 1: ____________  Revisor 2: ____________  Fecha: ________", "",
          "## Cobertura de intenciones en alcance", "",
          "| Intención | Familia | Guía | Secciones | Cubierta (revisor) |", "|---|---|---|---|---|"]
    L += [f"| {r['intent']} | {r['familia']} | {r['guia_id']} | {r['secciones'].replace(';', ', ')} | [ ] |"
          for r in imap if r["en_alcance"] == "sí"]
    L += ["", "Fuera de alcance: " + "; ".join(f"`{r['intent']}`: {r['motivo_si_no']}" for r in imap if r["en_alcance"] != "sí"), "",
          "Historial de ajustes del buscador: `artifacts/evaluation/retrieval_intents_v2/propuestas_guias.md` (propuestas y decisiones)."]
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{OUT}: {len(docs)} guías, {len(ch)} secciones")


if __name__ == "__main__":
    main()
