"""Crea un modelo Qwen2 DIMINUTO y aleatorio + tokenizer local para probar el pipeline sin internet ni GPU.

No sirve para calidad: solo verifica plantilla, máscara, Trainer, guardado y recarga del adaptador.
La plantilla de chat replica el formato ChatML de Qwen2.5-Instruct (rama sin herramientas).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tests" / "tmp" / "tiny_qwen2"

QWEN25_TEMPLATE = (
    "{%- if messages[0]['role'] == 'system' %}"
    "{{- '<|im_start|>system\\n' + messages[0]['content'] + '<|im_end|>\\n' }}"
    "{%- else %}"
    "{{- '<|im_start|>system\\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant.<|im_end|>\\n' }}"
    "{%- endif %}"
    "{%- for message in messages %}"
    "{%- if (message.role == 'user') or (message.role == 'system' and not loop.first) or (message.role == 'assistant') %}"
    "{{- '<|im_start|>' + message.role + '\\n' + message.content + '<|im_end|>' + '\\n' }}"
    "{%- endif %}"
    "{%- endfor %}"
    "{%- if add_generation_prompt %}{{- '<|im_start|>assistant\\n' }}{%- endif %}"
)


def main():
    from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers
    from transformers import PreTrainedTokenizerFast, Qwen2Config, Qwen2ForCausalLM

    texts = [p.read_text(encoding="utf-8") for p in (ROOT / "data" / "corpus").glob("*.md")]
    # El seed de ensayo se archivó el 28-11-2026 (corpus v2); solo se usa para entrenar el tokenizer diminuto.
    seed = ROOT / "data" / "archive" / "raw" / "seed_academico_v1.jsonl"
    if not seed.exists():
        seed = ROOT / "data" / "raw" / "seed_academico_v1.jsonl"
    for line in open(seed, encoding="utf-8"):
        r = json.loads(line)
        texts += [r["query"], r["expected_response"]]
    sys.path.insert(0, str(ROOT / "src"))
    from common import SYSTEM_PROMPT
    texts.append(SYSTEM_PROMPT)

    specials = ["<|endoftext|>", "<|im_start|>", "<|im_end|>"]
    tk = Tokenizer(models.BPE())
    tk.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tk.decoder = decoders.ByteLevel()
    tk.train_from_iterator(texts, trainers.BpeTrainer(vocab_size=3000, special_tokens=specials,
                                                      initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
    tok = PreTrainedTokenizerFast(tokenizer_object=tk, eos_token="<|im_end|>", pad_token="<|endoftext|>",
                                  additional_special_tokens=["<|im_start|>"])
    tok.chat_template = QWEN25_TEMPLATE
    OUT.mkdir(parents=True, exist_ok=True)
    tok.save_pretrained(OUT)

    cfg = Qwen2Config(vocab_size=len(tok), hidden_size=64, intermediate_size=128, num_hidden_layers=2,
                      num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=4096,
                      eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"), pad_token_id=tok.pad_token_id,
                      tie_word_embeddings=True)
    Qwen2ForCausalLM(cfg).save_pretrained(OUT)
    print(f"modelo diminuto -> {OUT} (vocab {len(tok)})")


if __name__ == "__main__":
    main()
