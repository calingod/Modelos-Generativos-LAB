# IntentAug - Generación de Consultas Sintéticas para Mejorar la Clasificación de Intenciones en Atención Bancaria

Este repositorio contiene el código fuente, diseño metodológico y protocolo experimental de **IntentAug**, un asistente web generativo diseñado para brindar orientación inicial ante incidentes bancarios (tarjetas retenidas, retiros sin entrega de efectivo y transferencias pendientes) utilizando procesamiento de lenguaje natural (NLP).

El proyecto está desarrollado en el marco del curso *Modelos Generativos de Inteligencia Artificial* de la Universidad Privada Antenor Orrego (UPAO).

## 👥 Integrantes
* Alonso Vidal, John Steven
* Chafloque Reyes, Anabel
* Rivas Machuca, Marlon Sebastian
* Saldaña Zumaran, Jose Guillermo

**Docente:** Ing. Milton Vasquez Pari  
**Programa:** Ingeniería de Sistemas e Inteligencia Artificial (2026)

---

## 🎯 Descripción del Proyecto
El sistema aborda el problema de la interpretación de incidentes bancarios complejos o combinados expresados en lenguaje natural por los usuarios. Combina una arquitectura de **Recuperación Aumentada por Generación (RAG)** con la especialización de un modelo de lenguaje de pesos abiertos (**Qwen2.5-1.5B-Instruct**) mediante el uso de adaptadores eficientes de bajo rango (**QLoRA**).

### Características Clave
* **Orientación Combinada:** Capacidad de interpretar y estructurar respuestas para múltiples incidentes reportados en un mismo mensaje.
* **Memoria Conversacional Activa:** Conserva el contexto de la conversación para gestionar aclaraciones y refinar los hechos del cliente.
* **Trazabilidad y Control:** Genera respuestas referenciadas basándose estrictamente en un corpus documental con metadatos versionados de guías bancarias oficiales/académicas.
* **Mitigación de Alucinaciones:** Ante información insuficiente, el asistente solicita aclaraciones en lugar de emitir diagnósticos sin respaldo.

---

## 🏗️ Arquitectura y Tecnologías
La solución se compone de los siguientes módulos y componentes tecnológicos:

* **Modelo Base:** `Qwen/Qwen2.5-1.5B-Instruct` (Alternativo: `Qwen2.5-7B-Instruct`) ejecutado bajo cuantización de 4 bits (NF4).
* **Embeddings e Indexación:** `intfloat/multilingual-e5-small` con la base de datos vectorial **Chroma**.
* **Dataset Base:** `BANKING77-es-la` enriquecido de forma supervisada para la generación sintética y paráfrasis lingüísticas.
* **Interfaz de Usuario:** Prototipo web interactivo construido en **Gradio**.
* **Ecosistema de Entrenamiento:** PyTorch, Transformers, PEFT, TRL y bitsandbytes optimizado para entornos con restricciones de memoria (RTX 4060 Mobile / Google Colab T4).

---

## 📊 Dataset y Flujo Experimental
El proyecto plantea la construcción de un corpus especializado de **750 ejemplos** de interacciones revisados manualmente:
* **Entrenamiento:** 500 ejemplos
* **Validación:** 100 ejemplos
* **Prueba:** 150 escenarios reservados (evaluación formal e informal/ortográfica)

### Métricas de Evaluación
El protocolo experimental compara directamente la línea base (`Qwen Base + RAG`) frente al modelo especializado (`Qwen + QLoRA + RAG`) evaluando:
1. **Adecuación Global** y Cobertura de Pasos Críticos.
2. **Fidelidad Factual** y consistencia de Citas Válidas.
3. **Pertinencia de Aclaraciones** en situaciones ambiguas.
4. **Desempeño Operativo:** Latencia (p50/p90) y Memoria Pico.
5. **Equidad Lingüística:** Control de brecha de rendimiento entre el lenguaje formal y coloquial.

---

## 🔒 Privacidad y Gobernanza Ética
El diseño arquitectónico se alinea estrictamente con la **Ley N.º 29733 (Ley de Protección de Datos Personales en Perú)** y estándares internacionales (UNESCO / IEEE):
* Exclusión absoluta de credenciales, PINs, OTPs y números de tarjeta en los datos de entrenamiento.
* Minimización de datos en el almacenamiento conversacional de las sesiones de prueba con depuración automática a los 30 días.
* Transparencia mediante etiquetas explícitas que informan el uso de IA e interfaces que exponen las fuentes documentales utilizadas.

---

## 📂 Estructura del Repositorio (Próximamente)
```text
├── data/               # Particiones del dataset (train, val, test) y corpus documental
├── src/
│   ├── retrieval/      # Scripts de embedding e indexación con Chroma
│   ├── training/       # Notebooks y scripts para el fine-tuning QLoRA
│   └── app/            # Código de la interfaz de Gradio y orquestación RAG
├── evaluation/         # Scripts de cálculo de métricas y logs de inferencia
└── README.md
```
