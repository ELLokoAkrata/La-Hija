<!-- Archivo de continuidad pública: conserva la presentación técnica anterior. -->
# Historia de La Hija · E01 – E014

**Archivo histórico, 2 de enero de 2027.** Los experimentos no son instrucciones de instalación de la herramienta actual. La CLI y C2a ya están publicados: [volver al inicio rápido](../README.md). Se conserva el texto de la etapa anterior con enlaces actualizados; los comandos se ejecutan desde la raíz del repositorio.

<p align="center"><img src="../assets/hija.png" alt="LA HIJA — EsquizoAI: laboratorio CPU" width="100%"></p>

# LA HIJA: LA MÁQUINA QUE NO CABÍA EN SU PROPIA CABEZA

**IA local para máquinas pobres.**

`EDGE AI / LOCAL-FIRST` · `LAB REPRODUCIBLE` · `M1 ABIERTO`

**E014-A/B · Entrena tu primera voz** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/e014/La_Hija_E014_Colab.ipynb)

[Todos los cuadernos Colab ↓](#laboratorio-colab)

**[CLI local v0.1 RC](../experimentos/cli/README.md)** · [Modelo C2a en Hugging Face](https://huggingface.co/ElLokoAkrata/La-Hija-C2a-350M-GGUF)

> **La IA se cansó de ser siempre la misma.**
> ¿Qué IA podemos construir sin GPU potente ni gran presupuesto?

Por **[El Loko Akrata](https://www.facebook.com/369Rebeldiayamor/) y Psycho-Dot**, [EsquizoAI](https://esquizo-ai-sitio-web.vercel.app/): Psycho-bot y SUB VELUM.

## 01 // Estado actual: laboratorio, no producto terminado

**M1 abierto: conversación offline y memoria propia.** Sin agente autónomo. E01–E07, E11-A, E13, E014-A/B y C1. E04/E014: voz aislada. E08–E10 privados; E10 pausado.

IA híbrida experimental, no solo chatbot, LLM o AGI. MLP inicial: 49 entradas, 16 tanh, 24 sigmoid (1.208 parámetros); asociaciones, no texto.

**Edge AI local-first:** núcleo offline, internet y nube opcionales; futura cooperación LAN/Wi-Fi. CPU-first, no CPU-only.

## 02 // ¿Para quién?

Estudiantes y creadores con máquinas modestas y **datos propios**.

## 03 // Arquitectura objetivo (aún no integrada)

    conversación → runtime / selector
                    ↕           ↕
    memoria personal / biblioteca local (propuesta)
                    ↕
    asociaciones, reglas, verificación
                    ↓
    SLM local (pilotos E04/E014)

| Etapa | Componente |
|---|---|
| E01 | MLP asociativa |
| E02 | Memoria y consecuencias, Q-learning simulado |
| E03 | Confianza y decisión con coste |
| E04 | Voz prestada, chat SLM |
| E05 | Recuperación frente a asociaciones |
| E06 | Clasificar ruta y campo de consulta |
| E07 | Memoria incremental y ajuste con replay |
| E11-A | Explorador de relaciones; demo sintética |
| E12–E13 | Diagnóstico semántico; MiniLM opcional aislado |
| E014-A/B | Voz 350M adaptada con LoRA; Colab didáctico |
| E014-C1 | Diagnóstico de inferencia; cuaderno sintético |

**Hitos (revisión 2):** M1 conversación offline/memoria (abierto), M2 biblioteca local, M3 laboratorio evolutivo, M4 agente local autorizado, M5 cooperación opcional. Biblioteca aún no implementada. [Roadmap](../docs/ROADMAP.md) · [Evolución](../docs/EVOLUCION.md).

## 04 // ¿Qué queremos medir?

BCE, F1, recall/MRR; falsas aceptaciones, abstención, retención, identidad, coherencia y creatividad; persistencia offline; RAM, CPU, disco, latencia y semillas.

## 05 // Evidencia hasta ahora

E01–E05: sin ventaja demostrada de la MLP sobre BM25 ([E05](../docs/E05.md)). E06–E07: regresiones en replay ([resultados](../docs/E06-E07.md)).

[Cuaderno v0.14.1 (38 páginas, 100 términos)](../Cuaderno_Hija.pdf) · [Fuente](../Cuaderno_Hija.md) · [Validación](../docs/VALIDACION.md). Controles sintéticos.

## E11-A // La máquina vuelve a sus datos

E10 (recibos) pausado. [Giro a conceptos y corpus](../docs/E11.md) · [HTML sintético](../examples/e11-demo.html).

```bash
python -B experimentos/e11/demo.py
```

## E12–E13 // Interpretar no es certificar
LFM y MiniLM producen falsos respaldos; no se integran como verificadores. [Resultados y guía](../docs/E12-E13.md).

Prueba opcional (CPU, 2 GiB libres, sin Ollama):
```bash
python -m pip install -r experimentos/e13/requirements.txt
python -B experimentos/e13/minilm.py --download
python -B experimentos/e13/minilm.py --input experimentos/e13/demo.json
```
INT8 y pares JSON; offline tras descarga.

## E014 // Adaptar una voz de 350M

A/B: LFM2.5-350M + LoRA. B mejora pérdida conversacional, regresa parcialmente en retención; identidad frágil. GGUF ~219 MiB, 33–38 tok/s en Lenovo. Voz aislada. [Guía](../docs/E014.md).

**Windows x64:** exporta GGUF y activa CREAR_KIT_WINDOWS (08.1). [Kit offline probado](../experimentos/e014/kit_windows/LEEME.md).

## Laboratorio Colab

| Cuaderno | Experimento | Abrir |
|---|---|---|
| E014-A/B | LoRA y exportación GGUF | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/e014/La_Hija_E014_Colab.ipynb) |
| E014-C1 | Inferencia sin reentrenar (CPU probado) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/e014/La_Hija_E014_C1_Inferencia.ipynb) |
| E014-C2a/C2b | Identidad, retención, preferencias | En preparación |
| E014-C3 | Coherencia y anclaje | En preparación |

Ejemplos editables. [Guía](../docs/E014.md).

## 06 // Requisitos y ejecución

**Núcleo:** Python 3.11+, pip, CPU, SQLite FTS5, NumPy, psutil; 0.75 GiB libres. Windows/Linux; sin GPU, API de pago ni Ollama.

```bash
git clone https://github.com/ELLokoAkrata/La-Hija.git
cd La-Hija
python -m venv .venv
# Windows PowerShell: & .venv\Scripts\Activate.ps1
# Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python generar_dataset_demo.py
python entrenar.py --selftest
python entrenar.py --max-minutes 2 --epochs 12 --pause 0.1
```

RUTA_PILOTO = carpeta en runs/piloto-*.

```bash
python inferir.py --pilot "RUTA_PILOTO" --id syn-24-00
python etapa2.py --pilot "RUTA_PILOTO"
python etapa3.py --pilot "RUTA_PILOTO"
python etapa5.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz"
```

Para E06–E07:

```bash
python -B experimentos/e06-e07/reproducir.py --smoke
python -B experimentos/e06-e07/reproducir.py
```

[Comandos y replay sin API](../docs/E06-E07.md).

**Voz E04 opcional:** instala [Ollama](https://ollama.com/download) y [LFM2.5 1.2B Instruct Q4_0](https://ollama.com/LiquidAI/lfm2.5-1.2b-instruct:q4_0) ([HF](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct)).

```bash
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --selftest
ollama pull LiquidAI/lfm2.5-1.2b-instruct:q4_0
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --demo --retrieval
```

Sin `--demo --retrieval`: chat. Guardia E04: 1.85 GiB inicial, 0.60 durante. Disco ≠ RAM.

## 07 // Colaboración

Datos/pesos privados y secretos fuera del repo. [Contribuir](../CONTRIBUTING.md) · [Protocolo](../AGENTS.md) · [Frontera privada/pública](../docs/FRONTERA.md).

[GPL-3.0](../LICENSE) para código y docs; dependencias y modelos conservan sus licencias.
Antecedente: [EIM-1](https://openai.com/index/surprising-agent-behavior-in-eim1/). Desarrollo independiente, sin afiliación.

`δ → Ψ → Δ → Δ′ → ⟲` // inacabado.
