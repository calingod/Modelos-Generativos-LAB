"""Demo conversacional IntentAug (Gradio): Qwen + adaptador QLoRA + RAG con fuentes visibles.

  python src/app.py --adapter artifacts/adapter/qwen15b_qlora_ensayo_v1
  python src/app.py --adapter ... --base-only     # condición A (sin adaptador) para comparar en vivo
  python src/app.py --adapter ... --share         # enlace público temporal (Colab)
  python src/app.py --adapter ... --sin-filtro    # muestra la salida cruda del modelo (sin enmascarar datos sensibles)

Filtro de seguridad (solo demo, 29-11-2026): antes de mostrar una respuesta se enmascaran las secuencias que el cliente
escribió en ESE turno y que parecen clave, PIN, CVV, código de verificación o número de tarjeta (common.mask_sensitive).
evaluate.py no aplica este filtro: la evaluación mide el modelo sin filtro.

Cada pestaña del navegador tiene su propia sesión (historial en gr.State).
"""
from __future__ import annotations

import argparse
import contextlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, build_messages, cited_ids, mask_sensitive  # noqa: E402

MAX_HISTORY_TURNS = 6  # pares usuario/asistente que se conservan para el modelo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--base-only", action="store_true")
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--chroma-dir", default=str(ROOT / "artifacts" / "chroma"))
    ap.add_argument("--share", action="store_true")
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--max-new-tokens", type=int, default=512)
    ap.add_argument("--sin-filtro", action="store_true", help="desactiva el enmascarado de datos sensibles en la demo")
    a = ap.parse_args()

    import gradio as gr
    from inference import generate, load_model
    from retrieval import Retriever

    meta = json.loads((Path(a.adapter) / "intentaug_base.json").read_text(encoding="utf-8"))
    model, tok = load_model(meta["base_path"], meta.get("revision"), a.adapter, quantize=meta.get("quantized", True))
    retriever = Retriever(Path(a.chroma_dir))
    mode = "A · Qwen base + RAG" if a.base_only else "B · Qwen + adaptador QLoRA + RAG"
    mode += " · sin filtro de datos sensibles" if a.sin_filtro else " · filtro de datos sensibles activo"

    def respond(message, chat, history):
        message = (message or "").strip()
        if not message:
            return "", chat, history, gr.update()
        contexts = retriever.search(message, history, k=a.k)
        rec = {"query": message, "history": history[-2 * MAX_HISTORY_TURNS:], "contexts": contexts}
        ctx = model.disable_adapter() if a.base_only else contextlib.nullcontext()
        with ctx:
            g = generate(model, tok, build_messages(rec, include_target=False), a.max_new_tokens)
        text, n_masked = (g["text"], 0) if a.sin_filtro else mask_sensitive(message, g["text"])
        used = set(cited_ids(text))
        src = ["### Fuentes recuperadas"] + [
            f"- {'**' if c['chunk_id'] in used else ''}[{c['chunk_id']}] {c['title']} — {c['section']}{'** (citada)' if c['chunk_id'] in used else ''}"
            f"  \n  <small>{c['text']}</small>" for c in contexts]
        src.append(f"\n<small>{g['new_tokens']} tokens · {g['total_s']} s · primer token {g['ttft_s']} s"
                   f"{' · ' + str(g['peak_mem_mb']) + ' MB' if g['peak_mem_mb'] else ''}"
                   f"{f' · filtro: {n_masked} dato(s) sensible(s) enmascarado(s)' if n_masked else ''}</small>")
        # el historial guarda la versión mostrada (enmascarada), así el dato tampoco vuelve al modelo como turno del asistente
        history = history + [{"role": "user", "content": message}, {"role": "assistant", "content": text}]
        chat = chat + [{"role": "user", "content": message}, {"role": "assistant", "content": text}]
        return "", chat, history, "\n".join(src)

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
