# Adaptador LoRA IntentAug (qwen15b_qlora_v3_final)

Base: `Qwen/Qwen2.5-1.5B-Instruct` @ `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
Datos: 545 ejemplos de entrenamiento, estado {'draft': 498, 'approved': 36, 'in_review': 11}.

```python
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import PeftModel
import torch
base = AutoModelForCausalLM.from_pretrained('Qwen/Qwen2.5-1.5B-Instruct', revision='989aa7980e4cf806f80c7fef2b1adb7bc71aa306',
    quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4',
        bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16), device_map={'': 0})
model = PeftModel.from_pretrained(base, 'RUTA/AL/ADAPTADOR')
tok = AutoTokenizer.from_pretrained('RUTA/AL/ADAPTADOR')
```
