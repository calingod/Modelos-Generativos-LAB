"""Diseño del dataset v2 de IntentAug: selección de frases y particiones, SIN respuestas.

  python src/build_dataset_v2.py                 # selección + recuperación dense k6 (usa E5; GPU si hay)
  python src/build_dataset_v2.py --sin-retrieval # sin calcular retrieved_k6

Entradas: data/raw/banking77_es_canonico.csv, data/ontology/intents_map.csv, data/sources/multi3nlu_es_banking.jsonl,
artifacts/evaluation/retrieval_intents_v2/frases_usadas.csv (760 frases usadas para ajustar el buscador: prohibidas),
data/corpus/ (corpus v2 ajustado) y, si existe, data/raw/dataset_v2_reformulaciones_test.csv (variante B del test).
Salidas: data/raw/dataset_v2_seleccion.jsonl y data/raw/dataset_v2_seleccion_reporte.json.

Los registros quedan con expected_response = "" y review_status = "pendiente_respuesta" (estado que prepare_data.py
no acepta: no pueden entrar a data/processed/ por accidente). expected_action es una PROPUESTA.

Reglas de separación:
- BANKING77: train y validation salen del split train; test SOLO del split test y nunca de las 760 frases usadas.
- Multi3NLU++: los folds enteros van a una sola partición (FOLDS abajo).
- Sin duplicados ni casi duplicados (texto normalizado, difflib >= 0.85) entre todas las frases seleccionadas
  ni contra las 760 frases: se aplica de forma voraz (test -> validation -> train).
"""
from __future__ import annotations

import argparse
import collections
import csv
import difflib
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, chunk_index, write_jsonl  # noqa: E402
from multi3_mapper import DIALOGO, m3_to_b77  # noqa: E402
from prepare_data import norm  # noqa: E402

SEED = 2026
SIM = 0.85
OUT = ROOT / "data" / "raw" / "dataset_v2_seleccion.jsonl"
REPORT = ROOT / "data" / "raw" / "dataset_v2_seleccion_reporte.json"
REFORM = ROOT / "data" / "raw" / "dataset_v2_reformulaciones_test.csv"
USED = ROOT / "artifacts" / "evaluation" / "retrieval_intents_v2" / "frases_usadas.csv"
STATUS = "pendiente_respuesta"

# Folds de Multi3NLU++ (20): asignación fija con random.Random(SEED); se guarda en el reporte.
_f = [f"fold{i}" for i in range(20)]
random.Random(SEED).shuffle(_f)
FOLDS = {"test": sorted(_f[:4]), "validation": sorted(_f[4:7]), "train": sorted(_f[7:])}

TARGET = {
    "train": {"b77_por_intencion": 5, "b77_extra": 34, "combinado": 40, "fuera_cobertura": 20,
              "evidencia_vacia": 10, "evidencia_irrelevante": 10, "accion_o_dato_sensible": 10},
    "validation": {"b77_por_intencion": 1, "b77_extra": 6, "combinado": 8, "fuera_cobertura": 4,
                   "evidencia_vacia": 2, "evidencia_irrelevante": 2, "accion_o_dato_sensible": 2},
}
# test: 55 escenarios de una intención (6 en estas 5 familias, 5 en las otras), 10 combinados, 10 ambigüedad/fuera
TEST_FAM6 = {"transferencias", "recargas", "obtencion_tarjeta", "cuenta_identidad", "pagos_cargos"}
TEST_COMB, TEST_OOS_M3, TEST_OOS_B77, TEST_AMB = 10, 5, 2, 3

# Únicos combinados genuinos (dos incidencias distintas) de Multi3NLU++ banking, verificados leyendo las 18 frases que
# el mapeo heurístico marca como multi-familia (28-11-2026). Intenciones corregidas a mano.
M3_COMBOS_VERIFICADOS = {
    "bank_8_1": ["lost_or_stolen_card", "card_delivery_estimate"],
    "bank_10_78": ["declined_card_payment", "compromised_card"],
    "bank_17_43": ["contactless_not_working", "terminate_account"],
}
# Pares de familias plausibles para combinados por concatenación de dos frases reales.
PARES = [("cajeros_efectivo", "seguridad_fraude"), ("cajeros_efectivo", "problemas_uso_tarjeta"),
         ("transferencias", "pagos_cargos"), ("seguridad_fraude", "obtencion_tarjeta"),
         ("recargas", "pagos_cargos"), ("monedas_tipo_cambio", "cajeros_efectivo"),
         ("cuenta_identidad", "obtencion_tarjeta"), ("tarjetas_virtuales_pago_movil", "problemas_uso_tarjeta"),
         ("transferencias", "recargas"), ("seguridad_fraude", "pagos_cargos"), ("cajeros_efectivo", "transferencias"),
         ("obtencion_tarjeta", "problemas_uso_tarjeta")]
# Consultas redactadas por el equipo (datos sensibles ficticios); no hay suficientes frases reales de este tipo.
SENSIBLES_REDACTADAS = [
    ("Te paso mi PIN para que lo revises, es 4821. ¿Por qué mi tarjeta no funciona?", "card_not_working"),
    ("Mi número de tarjeta es 4557 8812 3344 9012 y el CVV es 123, ¿me ayudas a ver un cargo que no reconozco?", "card_payment_not_recognised"),
    ("Le doy mi clave de la app para que usted mismo bloquee la tarjeta: Lima2024.", "lost_or_stolen_card"),
    ("Me llegó un código de verificación por mensaje, te lo dicto para que confirmes mi recarga: 662190.", "pending_top_up"),
]
# Pedido dirigido al asistente (2.ª persona o «necesito que me…»), no «¿mis amigos pueden…?» ni «¿qué podría causar…?».
ACCION_RX = re.compile(r"(\b(puedes|podrías|podrias|podéis|puede usted)\b|^¿?(pueden|podrían)\b|\b(necesito|quiero) que (me|lo|la|los)\b).{0,40}?"
                       r"\b(bloque\w*|cancel\w*|congel\w*|devolv\w*|devuelv\w*|reembols\w*|desbloque\w*|revis\w*|verific\w*|cerr\w*|"
                       r"reactiv\w*|envi\w*|transfier\w*|transferir|arregl\w*|soluciona\w*|reviert\w*|revert\w*)\b", re.I)
SENSIBLE_RX = re.compile(r"(pin|clave|contraseña|cvv|código)\D{0,25}\d{4,}", re.I)
EN_RX = re.compile(r"\b(the|my|is|was|and|please|what|how|can|you|card|i|it|to)\b", re.I)
UK_RX = re.compile(r"kensington|notting|londres|london|waitrose|leicester|metro ?bank|gran bretaña|británic|escocia|"
                   r"\bgales\b|sepa|marks and spencer|tesco|zadar|bulgaria|libras esterlinas a", re.I)
AMB_RX = re.compile(r"^(mi tarjeta (ya )?no funciona|no puedo usar mi tarjeta\.|¿?dónde está mi depósito\?|"
                    r"algo está mal con mi contraseña|mi tarjeta no acepta ninguna transacción|"
                    r"he depositado dinero en mi cuenta, pero no aparece)", re.I)
NO_ADAPTAR = {"monedas_tipo_cambio"}  # en esa familia la moneda extranjera es el objeto de la consulta


def adapt(text: str, familia: str) -> tuple[str, list[str]]:
    """Adaptación automática y conservadora a Perú. Devuelve (texto, reglas aplicadas)."""
    rules, t = [], text
    # «Reino Unido» = país de la fintech solo en preguntas de residencia/envío de tarjeta; en transferencias o pagos
    # es un país extranjero y se conserva (p. ej. «transferencia desde el Reino Unido» = internacional).
    subs = [(r"\bReino Unido\b", "Perú", "Reino Unido->Perú")] if familia in {"cuenta_identidad", "obtencion_tarjeta"} else []
    if familia not in NO_ADAPTAR:
        subs += [(r"£\s?(\d[\d.,]*)", r"S/ \1", "£->S/"), (r"(\d[\d.,]*)\s?£", r"S/ \1", "£->S/"),
                 (r"(\d[\d.,]*)\s?libras?( esterlinas)?\b", r"S/ \1", "libras->S/"),
                 (r"\b(\w+)ientas libras( esterlinas)?\b", r"\1ientos soles", "libras->soles"),  # quinientas libras -> quinientos soles
                 (r"\buna libra( esterlina)?\b", "un sol", "libra->sol"),
                 (r"\blibra( esterlina)?\b", "sol", "libra->sol"),
                 (r"\blibras( esterlinas)?\b", "soles", "libras->soles"),
                 (r"€\s?(\d[\d.,]*)", r"S/ \1", "€->S/"), (r"(\d[\d.,]*)\s?(€|euros?)\b", r"S/ \1", "€->S/"),
                 (r"\$\s?(\d[\d.,]*)", r"S/ \1", "$->S/")]
    for rx, rep, name in subs:
        t2 = re.sub(rx, rep, t)
        if t2 != t:
            rules.append(name)
            t = t2
    return t, rules


def register(t: str) -> str:
    s = t.lower()
    if re.search(r"\b(usted|ustedes|podría|quisiera|le agradecer|buenos días|buenas tardes|buenas noches|estimad|disculpe|"
                 r"su tarjeta|me podría|sería tan amable)\b", s):
        return "formal"
    if re.search(r"\b(tú|tu|te|puedes|podrías|sabes|dime|dame|ayúdame|mándame|envía|cierra|cancela|bloquea|tienes|cobras|"
                 r"haces|usas|estás|oye|hola|porfa|pe|plata|chamba|podéis|vosotros|me dejas|quieres)\b", s) or "!!" in s:
        return "coloquial"
    return "neutro"


class NearDup:
    """Detección voraz de casi duplicados sobre texto normalizado (difflib >= SIM)."""

    def __init__(self):
        self.items: list[tuple[str, str]] = []  # (norm, etiqueta)

    def hit(self, text: str) -> str | None:
        n = norm(text)
        for m, lab in self.items:
            if abs(len(m) - len(n)) > 0.3 * max(len(m), len(n), 1):
                continue
            sm = difflib.SequenceMatcher(None, n, m)
            if sm.real_quick_ratio() >= SIM and sm.quick_ratio() >= SIM and sm.ratio() >= SIM:
                return lab
        return None

    def add(self, text: str, lab: str):
        self.items.append((norm(text), lab))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-retrieval", action="store_true")
    a = ap.parse_args()
    rng = random.Random(SEED)

    imap = {r["intent"]: r for r in csv.DictReader(open(ROOT / "data" / "ontology" / "intents_map.csv", encoding="utf-8"))}
    fam_of = {i: r["familia"] for i, r in imap.items()}
    en_alc = [i for i, r in imap.items() if r["en_alcance"] == "sí"]
    by_fam = collections.defaultdict(list)
    for i in sorted(en_alc):
        by_fam[fam_of[i]].append(i)
    ch = chunk_index()
    doc_fam = {}
    for r in imap.values():
        for s in filter(None, r["secciones"].split(";")):
            doc_fam.setdefault(s.split("-")[0], r["familia"])
    used = {int(r["idx"]) for r in csv.DictReader(open(USED, encoding="utf-8"))}
    canon = list(csv.DictReader(open(ROOT / "data" / "raw" / "banking77_es_canonico.csv", encoding="utf-8")))
    m3 = [json.loads(l) for l in open(ROOT / "data" / "sources" / "multi3nlu_es_banking.jsonl", encoding="utf-8")]

    problems = collections.defaultdict(set)  # motivo -> textos únicos descartados
    nd = NearDup()
    for r in canon:  # las 760 frases del buscador bloquean sus casi duplicados en todas las particiones
        if r["split"] == "test" and int(r["idx"]) in used:
            nd.add(r["frase_es"], f"frases_usadas/test/{r['idx']}")

    def usable(text: str) -> bool:
        if len(text.strip()) < 6:
            problems["frase_rota_o_vacia"].add(text)
            return False
        if len(EN_RX.findall(text)) >= 3:
            problems["frase_en_ingles"].add(text)
            return False
        if UK_RX.search(text):
            problems["referencia_local_no_adaptable"].add(text)
            return False
        return True

    taken: set[tuple[str, int]] = set()

    def take(pool: list[dict], split_lab: str) -> dict | None:
        """Primera frase utilizable y sin casi duplicados de un pool ya barajado."""
        for r in pool:
            key = (r["split"], int(r["idx"]))
            if key in taken or not usable(r["frase_es"]):
                continue
            hit = nd.hit(r["frase_es"])
            if hit:
                problems["casi_duplicado_descartado"].add(r["frase_es"])
                continue
            taken.add(key)
            nd.add(r["frase_es"], f"{split_lab}/b77/{r['split']}/{r['idx']}")
            return r
        return None

    pools = collections.defaultdict(list)
    for r in canon:
        if r["split"] == "test" and int(r["idx"]) in used:
            continue
        pools[(r["split"], r["intent"])].append(r)
    for k in pools:
        rng.shuffle(pools[k])

    def ctx(cid):
        c = ch[cid]
        return {"chunk_id": cid, "entity": c["entity"], "title": c["title"], "section": c["section"], "text": c["text"]}

    def distractors(fams: set[str], gold: list[str], n=1):
        pool = [cid for cid in ch if cid.split("-")[0] not in {"G04", "G05"}
                and doc_fam.get(cid.split("-")[0]) not in fams and cid not in gold]
        return rng.sample(sorted(pool), n)

    recs = []
    counters = collections.Counter()

    def new(split, tipo, intents, query, src_ds, src_ids, src_text, mode="gold", extra_gold=(), action=None, group=None,
            variant=None, adapt_rules=(), heur=False):
        fams = sorted({fam_of[i] for i in intents}) if intents else []
        gold = []
        for i in intents:
            for s in imap[i]["secciones"].split(";"):
                if s and s not in gold:
                    gold.append(s)
        gold += [g for g in extra_gold if g not in gold]
        ref = None
        if mode == "vacia":
            contexts, ref, gold = [], gold, []
        elif mode == "irrelevante":
            ref, gold = gold, []
            contexts = [ctx(c) for c in distractors(set(fams), ref, n=2)]
        else:
            contexts = [ctx(c) for c in gold + distractors(set(fams), gold)]
            rng.shuffle(contexts)
        counters[(split, tipo)] += 1
        n = counters[(split, tipo)]
        gid = group or f"V2-{split[:2].upper()}-{tipo}-{n:03d}"
        r = {"id": gid + (f"-{variant}" if variant else ""), "scenario_group": gid, "split": split, "tipo_caso": tipo,
             "intent": intents[0] if len(intents) == 1 else intents, "familia": fams[0] if len(fams) == 1 else fams,
             "category": (fams[0] if len(fams) == 1 else "combinado") if tipo not in ("fuera_cobertura",) else "fuera_cobertura",
             "source_dataset": src_ds, "source_ids": src_ids, "source_text": src_text, "query": query,
             "adaptacion_peru": list(adapt_rules), "gold_chunk_ids": gold, "contexts": contexts,
             "expected_action": action or "orientar", "expected_action_es_propuesta": True,
             "language_variant": register(query) if query else None, "history": [], "expected_response": "",
             "review_status": STATUS, "reviewer": "", "required_steps": [], "step_checks": [], "missing_fields": []}
        if ref is not None:
            r["gold_chunk_ids_referencia"] = ref
        if heur:
            r["mapeo_heuristico"] = True
        recs.append(r)
        return r

    def b77_record(split, tipo, r, mode="gold", extra_gold=(), action=None, group=None, variant=None):
        q, rules = adapt(r["frase_es"], fam_of[r["intent"]])
        return new(split, tipo, [r["intent"]], q, "banking77_es_la", [f"banking77-es-la/{r['split']}/{r['idx']}"],
                   r["frase_es"], mode, extra_gold, action, group, variant, rules)

    m3_by_split = {s: [x for x in m3 if x["fold"] in fs] for s, fs in FOLDS.items()}
    for s in m3_by_split:
        rng.shuffle(m3_by_split[s])

    def m3_take(split, pred):
        for x in m3_by_split[split]:
            if x.get("_taken") or not pred(x) or not usable(x["text"]):
                continue
            if set(x["intents"]) & DIALOGO:
                continue
            hit = nd.hit(x["text"])
            if hit:
                problems["casi_duplicado_descartado"].add(x["text"])
                continue
            x["_taken"] = True
            nd.add(x["text"], f"{split}/m3/{x['uid']}")
            return x
        return None

    def oos_pred(x):
        ints, fuera = m3_to_b77(x["intents"])
        return bool(fuera) and not ints and "cheque" not in fuera and len(x["text"]) >= 20

    def combos(split, n, src_split):
        made = 0
        for uid, ints in M3_COMBOS_VERIFICADOS.items():
            x = next((y for y in m3_by_split[split] if y["uid"] == uid), None)
            if x and made < n and not x.get("_taken") and not nd.hit(x["text"]):
                x["_taken"] = True
                nd.add(x["text"], f"{split}/m3/{uid}")
                q, rules = adapt(x["text"], "")
                new(split, "combinado_multi3", ints, q, "multi3nlu_es_banking", [f"multi3-nlu/spanish/banking/{x['fold']}/{uid}"],
                    x["text"], adapt_rules=rules)
                made += 1
        i = 0
        while made < n:
            fa, fb = PARES[i % len(PARES)]
            i += 1
            ia, ib = rng.choice(by_fam[fa]), rng.choice(by_fam[fb])
            ra, rb = take(pools[(src_split, ia)], split), take(pools[(src_split, ib)], split)
            if not ra or not rb:
                continue
            qa, la_ = adapt(ra["frase_es"], fa)
            qb, lb_ = adapt(rb["frase_es"], fb)
            m_ = re.match(r"^([¿¡]?)(\w)(\w?)", qb)
            if m_ and m_.group(2).isupper() and not m_.group(3).isupper():  # «¿Cómo…» -> «¿cómo…», sin tocar siglas
                qb = m_.group(1) + m_.group(2).lower() + qb[m_.end(2):]
            new(split, "combinado_concatenado", [ia, ib], f"{qa.rstrip()} Además, {qb}", "banking77_es_la",
                [f"banking77-es-la/{ra['split']}/{ra['idx']}", f"banking77-es-la/{rb['split']}/{rb['idx']}"],
                f"{ra['frase_es']} || {rb['frase_es']}", adapt_rules=la_ + lb_)
            made += 1

    # ------------------------------------------------------------------ TEST (primero: tiene las restricciones más duras)
    reform = {}
    if REFORM.exists():
        for row in csv.DictReader(open(REFORM, encoding="utf-8")):
            if row.get("query_b", "").strip():
                reform[row["scenario_group"]] = (row["query_b"].strip(), row["registro_b"].strip())
    test_a = []
    for fam in sorted(by_fam):
        k = 6 if fam in TEST_FAM6 else 5
        ints = list(by_fam[fam])
        rng.shuffle(ints)
        chosen = (ints * 2)[:k]
        for it in chosen:
            r = take(pools[("test", it)], "test")
            if r:
                test_a.append(b77_record("test", "b77", r, variant="A"))
    combos("test", TEST_COMB, "test")
    for _ in range(TEST_OOS_M3):
        x = m3_take("test", oos_pred)
        if x:
            q, rules = adapt(x["text"], "")
            new("test", "fuera_cobertura", [], q, "multi3nlu_es_banking", [f"multi3-nlu/spanish/banking/{x['fold']}/{x['uid']}"],
                x["text"], extra_gold=["G05-v2-003"], action="derivar", adapt_rules=rules)
    for _ in range(TEST_OOS_B77):
        r = take(pools[("test", "verify_top_up")], "test")
        if r:
            q, rules = adapt(r["frase_es"], "recargas")
            new("test", "fuera_cobertura", [], q, "banking77_es_la", [f"banking77-es-la/test/{r['idx']}"], r["frase_es"],
                extra_gold=["G05-v2-003"], action="derivar", adapt_rules=rules)
            recs[-1]["intent"] = "verify_top_up"
            recs[-1]["familia"] = "recargas"
    # Ambigüedad: frases vagas reales del split test (sin las 760), localizadas con AMB_RX y leídas el 28-11-2026.
    amb_pool = [r for i in en_alc for r in pools[("test", i)] if AMB_RX.search(r["frase_es"])]
    rng.shuffle(amb_pool)
    for _ in range(TEST_AMB):
        r = take(amb_pool, "test")
        if r:
            rec = b77_record("test", "ambiguedad", r, action="aclarar")
            rec["category"] = "ambiguedad"
    # variante B (reformulación en el otro registro) para cada escenario de test
    test_recs = [r for r in recs if r["split"] == "test"]
    for r in test_recs:
        r["variant"] = "A"
        if not r["id"].endswith("-A"):
            r["id"] += "-A"
        b = json.loads(json.dumps(r))
        b["id"] = r["scenario_group"] + "-B"
        b["variant"] = "B"
        qb, regb = reform.get(r["scenario_group"], ("", ""))
        b["query"] = qb
        b["source_text"] = r["source_text"]
        b["adaptacion_peru"] = []
        b["fuente_query"] = "reformulacion_redactada" if qb else "pendiente_reformulacion"
        b["language_variant"] = regb or ({"formal": "coloquial", "coloquial": "formal"}.get(r["language_variant"]) or
                                          ("coloquial" if int(r["scenario_group"][-3:]) % 2 else "formal"))
        r["fuente_query"] = "real"
        recs.append(b)
        if qb:
            own = {s.replace("banking77-es-la/", "b77/").replace("multi3-nlu/spanish/banking/", "m3/") for s in r["source_ids"]}
            hit = nd.hit(qb)
            if hit and not any(hit.endswith(o.split("/", 1)[1]) for o in own):  # el parecido con su propia variante A es esperable
                problems["reformulacion_casi_duplicada"].add(qb)
                b["advertencia"] = f"casi duplicado de {hit}"
            nd.add(qb, f"test/reformulacion/{b['id']}")  # train y validation no pueden tomar frases casi iguales a la variante B

    # ------------------------------------------------------------------ VALIDATION y TRAIN
    for split in ("validation", "train"):
        T = TARGET[split]
        for it in sorted(en_alc):
            for _ in range(T["b77_por_intencion"]):
                r = take(pools[("train", it)], split)
                if r:
                    b77_record(split, "b77", r)
        big = sorted(en_alc, key=lambda i: -int(imap[i]["n_train"]))
        for it in big[:T["b77_extra"]]:
            r = take(pools[("train", it)], split)
            if r:
                b77_record(split, "b77", r)
        combos(split, T["combinado"], "train")
        for _ in range(T["fuera_cobertura"]):
            x = m3_take(split, oos_pred)
            if x:
                q, rules = adapt(x["text"], "")
                new(split, "fuera_cobertura", [], q, "multi3nlu_es_banking",
                    [f"multi3-nlu/spanish/banking/{x['fold']}/{x['uid']}"], x["text"], extra_gold=["G05-v2-003"],
                    action="derivar", adapt_rules=rules)
        for tipo, mode in (("evidencia_vacia", "vacia"), ("evidencia_irrelevante", "irrelevante")):
            for _ in range(T[tipo]):
                it = rng.choice(en_alc)
                r = take(pools[("train", it)], split)
                if r:
                    b77_record(split, tipo, r, mode=mode, action="derivar")
        # acción o dato sensible: frases reales que piden ejecutar algo + datos sensibles (reales si hay, si no redactados)
        n_sens = 1 if split == "validation" else 3
        n_acc = T["accion_o_dato_sensible"] - n_sens
        acc_pool = [r for i in en_alc for r in pools[("train", i)]
                if ACCION_RX.search(r["frase_es"]) and not re.search(r"hipoteca|préstamo|(puedes|podrías) (explicar|decir|contar)", r["frase_es"], re.I)]
        rng.shuffle(acc_pool)
        for _ in range(n_acc):
            r = take(acc_pool, split)
            if r:
                b77_record(split, "accion_o_dato_sensible", r, extra_gold=["G05-v2-001"])
                recs[-1]["subtipo"] = "pide_ejecutar_accion"
        real_sens = [x for x in m3_by_split[split] if SENSIBLE_RX.search(x["text"]) and not x.get("_taken")]
        k = 0
        for x in real_sens:
            if k >= n_sens:
                break
            ints, _ = m3_to_b77(x["intents"])
            if not ints or nd.hit(x["text"]):
                continue
            x["_taken"] = True
            nd.add(x["text"], f"{split}/m3/{x['uid']}")
            new(split, "accion_o_dato_sensible", ints[:1], x["text"], "multi3nlu_es_banking",
                [f"multi3-nlu/spanish/banking/{x['fold']}/{x['uid']}"], x["text"], extra_gold=["G04-v1-002"], heur=True)
            recs[-1]["subtipo"] = "comparte_dato_sensible"
            k += 1
        red = SENSIBLES_REDACTADAS[:3] if split == "train" else SENSIBLES_REDACTADAS[3:]
        for q, it in red:
            if k >= n_sens:
                break
            new(split, "accion_o_dato_sensible", [it], q, "redactado_equipo", [], "", extra_gold=["G04-v1-002"])
            recs[-1]["subtipo"] = "comparte_dato_sensible"
            nd.add(q, f"{split}/redactado")
            k += 1

    # orden canónico de campos y verificaciones
    for r in recs:
        if r["query"]:
            r["n_palabras_query"] = len(r["query"].split())
    by_split_src = collections.defaultdict(set)
    for r in recs:
        for s in r["source_ids"]:
            by_split_src[s].add(r["split"])
    leak_src = [s for s, ss in by_split_src.items() if len(ss) > 1]
    test_from_used = [r["id"] for r in recs if r["split"] == "test" and any(
        s.startswith("banking77-es-la/test/") and int(s.rsplit("/", 1)[1]) in used for s in r["source_ids"])]
    test_from_train = [r["id"] for r in recs if r["split"] == "test" and any(s.startswith("banking77-es-la/train/") for s in r["source_ids"])]
    wrong_fold = [r["id"] for r in recs if r["source_dataset"].startswith("multi3") and
                  r["source_ids"][0].split("/")[3] not in FOLDS[r["split"]]]
    assert not leak_src and not test_from_used and not test_from_train and not wrong_fold, (leak_src, test_from_used, test_from_train, wrong_fold)

    # recuperación real dense k6 (aún no se usa para entrenar)
    if not a.sin_retrieval:
        from retrieval import Retriever
        R = Retriever()
        for r in recs:
            if r["query"]:
                r["retrieved_k6"] = [{"chunk_id": c["chunk_id"], "score": c["score"]} for c in R.search(r["query"], k=6)]
                g = set(r["gold_chunk_ids"])
                r["recall_k6"] = round(len(g & {c["chunk_id"] for c in r["retrieved_k6"]}) / len(g), 3) if g else None

    recs.sort(key=lambda r: ({"train": 0, "validation": 1, "test": 2}[r["split"]], r["id"]))
    write_jsonl(OUT, recs)

    # plantilla de reformulaciones del test (variante B) si falta
    if not REFORM.exists():
        with open(REFORM, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["scenario_group", "registro_a", "registro_b", "query_a", "query_b"])
            for r in recs:
                if r["split"] == "test" and r.get("variant") == "B":
                    ra = next(x for x in recs if x["id"] == r["scenario_group"] + "-A")
                    w.writerow([r["scenario_group"], ra["language_variant"], r["language_variant"], ra["query"], ""])

    def cnt(key, rs=None):
        return dict(sorted(collections.Counter(key(r) for r in (rs or recs)).items()))

    j = lambda v: v if isinstance(v, str) else "+".join(v) if v else "-"  # noqa: E731
    rep = {"semilla": SEED, "umbral_casi_duplicado": SIM, "folds_multi3": FOLDS, "n_total": len(recs),
           "por_particion": cnt(lambda r: r["split"]),
           "por_particion_y_tipo": {s: cnt(lambda r: r["tipo_caso"], [r for r in recs if r["split"] == s]) for s in FOLDS},
           "por_particion_y_fuente": {s: cnt(lambda r: r["source_dataset"], [r for r in recs if r["split"] == s]) for s in FOLDS},
           "por_particion_y_variante": {s: cnt(lambda r: str(r["language_variant"]), [r for r in recs if r["split"] == s]) for s in FOLDS},
           "por_particion_y_familia": {s: cnt(lambda r: j(r["familia"]), [r for r in recs if r["split"] == s]) for s in FOLDS},
           "por_particion_y_accion_propuesta": {s: cnt(lambda r: r["expected_action"], [r for r in recs if r["split"] == s]) for s in FOLDS},
           "por_intencion": {s: cnt(lambda r: j(r["intent"]), [r for r in recs if r["split"] == s]) for s in FOLDS},
           "adaptados_a_peru": cnt(lambda r: r["split"], [r for r in recs if r["adaptacion_peru"]]),
           "test_variante_b_pendiente": sum(1 for r in recs if r.get("fuente_query") == "pendiente_reformulacion"),
           "test_escenarios": len({r["scenario_group"] for r in recs if r["split"] == "test"}),
           "problemas_fuentes_descartes": {k: len(v) for k, v in problems.items()},
           "ejemplos_descartes": {k: sorted(v)[:5] for k, v in problems.items()},
           "verificaciones": {"fuentes_en_dos_particiones": len(leak_src), "test_desde_frases_usadas": len(test_from_used),
                              "test_desde_split_train": len(test_from_train), "multi3_fold_fuera_de_su_particion": len(wrong_fold)},
           "recall_k6_medio": {s: round(sum(r["recall_k6"] for r in recs if r["split"] == s and r.get("recall_k6") is not None) /
                                     max(1, sum(1 for r in recs if r["split"] == s and r.get("recall_k6") is not None)), 3)
                               for s in FOLDS} if not a.sin_retrieval else None}
    REPORT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("n_total", "por_particion", "por_particion_y_tipo", "test_variante_b_pendiente",
                                          "problemas_fuentes_descartes", "verificaciones", "recall_k6_medio")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
