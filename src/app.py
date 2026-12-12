"""Demo conversacional IntentAug (Gradio): Qwen + adaptador QLoRA + RAG con fuentes visibles.

  python src/app.py --adapter artifacts/adapter/qwen15b_qlora_v3_borrador
  python src/app.py --adapter ... --merged        # SOLO DEMO: base bf16 + adaptador fusionado (menor latencia)
  python src/app.py --adapter ... --base-only     # condición A (sin adaptador) para comparar en vivo
  python src/app.py --adapter ... --share         # enlace público temporal (Colab)
  python src/app.py --adapter ... --sin-filtro    # muestra la salida cruda del modelo (sin enmascarar datos sensibles)

Buscador (12-12-2026): por defecto la configuración recomendada (retrieval.RECOMENDADA: modo, k, política de historial
«seguimiento» y anclas de seguridad), la misma que usa evaluate.py. El historial solo entra en la búsqueda si la consulta
es un seguimiento («¿y cuánto demora?»); el modelo sí recibe siempre los últimos turnos.

Respuesta en streaming. Si la respuesta cita un fragmento que no está entre las fuentes recuperadas, se muestra un aviso
visible (en la conversación y en el panel de fuentes).

--merged (12-12-2026): fusiona el adaptador con la base en bf16 para bajar la latencia de la demo. La evaluación sigue en
NF4 sin fusionar: lo que se reporta es ese modelo, no el fusionado.

Filtro de seguridad (solo demo, 29-11-2026): antes de mostrar una respuesta se enmascaran las secuencias que el cliente
escribió en ESE turno y que parecen clave, PIN, CVV, código de verificación o número de tarjeta (common.mask_sensitive).
Durante el streaming se retienen los dígitos finales hasta que el número termina, para no mostrar un dato a medias.
evaluate.py no aplica este filtro: la evaluación mide el modelo sin filtro.

Cada pestaña del navegador tiene su propia sesión (historial en gr.State).
"""
from __future__ import annotations

import argparse
import contextlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, build_messages, cited_ids, mask_sensitive  # noqa: E402
from retrieval import HISTORY_POLICIES, MODES, RECOMENDADA  # noqa: E402

MAX_HISTORY_TURNS = 6  # pares usuario/asistente que se conservan para el modelo
_TRAILING_DIGITS = re.compile(r"\d[\d \-]*$")


def citation_warning(text: str, contexts: list[dict]) -> str:
    """Aviso si la respuesta cita fragmentos que no se le entregaron (vacío si todo está en las fuentes)."""
    got = {c["chunk_id"] for c in contexts}
    bad = sorted({c for c in cited_ids(text) if c not in got})
    if not bad:
        return ""
    return (f"⚠️ **Aviso:** la respuesta cita {', '.join(bad)}, que no está entre las fuentes recuperadas para esta consulta. "
            f"Esa parte no tiene respaldo en la evidencia mostrada.")


def display_text(message: str, text: str, filtro: bool, final: bool) -> tuple[str, int]:
    """Texto a mostrar: enmascarado (si hay filtro) y, mientras se genera, sin los dígitos finales todavía incompletos."""
    if not filtro:
        return text, 0
    shown, n = mask_sensitive(message, text)
    if not final:
        shown = _TRAILING_DIGITS.sub("", shown)
    return shown, n


def sources_md(contexts: list[dict], used: set, warn: str, doc_query: str, message: str, stats: str = "") -> str:
    src = ["### Fuentes recuperadas"]
    if warn:
        src.append(warn + "\n")
    if doc_query != message:
        src.append(f"<small>Búsqueda con el turno anterior (seguimiento): «{doc_query}»</small>\n")
    src += [f"- {'**' if c['chunk_id'] in used else ''}[{c['chunk_id']}] {c['title']} — {c['section']}"
            f"{'** (citada)' if c['chunk_id'] in used else ''}  \n  <small>{c['text']}</small>" for c in contexts]
    if stats:
        src.append(f"\n<small>{stats}</small>")
    return "\n".join(src)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", default=str(ROOT / "artifacts" / "adapter" / "qwen15b_qlora_v3_final"),
                    help="predeterminado (12-12-2026): v3 final")
    ap.add_argument("--base-only", action="store_true")
    ap.add_argument("--merged", action="store_true", help="solo demo: base bf16 + adaptador fusionado (merge_and_unload)")
    ap.add_argument("--mode", default=RECOMENDADA["mode"], choices=MODES)
    ap.add_argument("--k", type=int, default=RECOMENDADA["k"])
    ap.add_argument("--history-policy", default=RECOMENDADA["history_policy"], choices=HISTORY_POLICIES)
    ap.add_argument("--sin-anclas", action="store_true", help="desactiva las anclas de seguridad del buscador")
    ap.add_argument("--chroma-dir", default=str(ROOT / "artifacts" / "chroma"))
    ap.add_argument("--share", action="store_true")
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--max-new-tokens", type=int, default=512)
    ap.add_argument("--sin-filtro", action="store_true", help="desactiva el enmascarado de datos sensibles en la demo")
    a = ap.parse_args()
    if a.merged and a.base_only:
        ap.error("--merged y --base-only no se combinan (el modelo fusionado no tiene disable_adapter)")

    import gradio as gr
    from inference import generate_stream, load_merged, load_model
    from retrieval import Retriever

    meta = json.loads((Path(a.adapter) / "intentaug_base.json").read_text(encoding="utf-8"))
    if a.merged:
        model, tok = load_merged(meta["base_path"], meta.get("revision"), a.adapter)
    else:
        model, tok = load_model(meta["base_path"], meta.get("revision"), a.adapter, quantize=meta.get("quantized", True))
    retriever = Retriever(Path(a.chroma_dir))
    anclas = not a.sin_anclas
    mode = "A · Qwen base + RAG" if a.base_only else "B · Qwen + adaptador QLoRA + RAG"
    mode += " · bf16 fusionado (solo demo)" if a.merged else " · NF4 + LoRA"
    mode += f" · buscador {a.mode} k={a.k}, historial «{a.history_policy}»{', anclas' if anclas else ''}"
    mode += " · sin filtro de datos sensibles" if a.sin_filtro else " · filtro de datos sensibles activo"
    filtro = not a.sin_filtro

    def respond(message, chat, history):
        message = (message or "").strip()
        if not message:
            yield "", chat, history, gr.update()
            return
        contexts = retriever.search(message, history, k=a.k, mode=a.mode, history_policy=a.history_policy, anclas=anclas)
        doc_query = retriever.last_query
        rec = {"query": message, "history": history[-2 * MAX_HISTORY_TURNS:], "contexts": contexts}
        chat = chat + [{"role": "user", "content": message}, {"role": "assistant", "content": ""}]
        yield "", chat, history, sources_md(contexts, set(), "", doc_query, message, "generando…")
        ctx = model.disable_adapter() if a.base_only else contextlib.nullcontext()
        g = None
        with ctx:
            for kind, val in generate_stream(model, tok, build_messages(rec, include_target=False), a.max_new_tokens):
                if kind == "parcial":
                    shown, _ = display_text(message, val, filtro, final=False)
                    chat[-1] = {"role": "assistant", "content": shown}
                    yield "", chat, history, gr.update()
                else:
                    g = val
        text, n_masked = display_text(message, g["text"], filtro, final=True)
        warn = citation_warning(text, contexts)
        chat[-1] = {"role": "assistant", "content": text + (f"\n\n{warn}" if warn else "")}
        stats = (f"{g['new_tokens']} tokens · {g['total_s']} s · primer token {g['ttft_s']} s · prompt {g['prompt_tokens']} tokens"
                 f"{' · ' + str(g['peak_mem_mb']) + ' MB' if g['peak_mem_mb'] else ''}"
                 f"{f' · filtro: {n_masked} dato(s) sensible(s) enmascarado(s)' if n_masked else ''}")
        # el historial guarda la versión mostrada (enmascarada, sin el aviso), así el dato tampoco vuelve al modelo
        history = history + [{"role": "user", "content": message}, {"role": "assistant", "content": text}]
        yield "", chat, history, sources_md(contexts, set(cited_ids(text)), warn, doc_query, message, stats)

    with gr.Blocks(title="IntentAug — orientación bancaria") as demo:
        gr.Markdown(f"## IntentAug · Asistente de orientación (fintech ficticia FinAndes Demo)\n"
                    f"Modo: **{mode}**. Prototipo académico: orienta, no ejecuta bloqueos, reclamos ni devoluciones.")
        history = gr.State([])
        with gr.Row():
            with gr.Column(scale=3):
                chat = gr.Chatbot(height=480, label="Conversación")
                box = gr.Textbox(placeholder="Ej.: El cajero se quedó con mi tarjeta y me descontó S/ 200, pero nunca salió el efectivo.",
                                 label="Tu mensaje")
                with gr.Row():
                    send = gr.Button("Enviar", variant="primary")
                    clear = gr.Button("Nueva conversación")
            with gr.Column(scale=2):
                sources = gr.Markdown("### Fuentes recuperadas\n(aparecerán aquí)")
        send.click(respond, [box, chat, history], [box, chat, history, sources])
        box.submit(respond, [box, chat, history], [box, chat, history, sources])
        clear.click(lambda: ("", [], [], "### Fuentes recuperadas\n(aparecerán aquí)"), None, [box, chat, history, sources])
    demo.launch(share=a.share, server_port=a.port)


if __name__ == "__main__":
    main()
