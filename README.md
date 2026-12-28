<p align="center"><img src="assets/hija.png" alt="LA HIJA — EsquizoAI: laboratorio CPU" width="100%"></p>

# LA HIJA: LA MÁQUINA QUE NO CABÍA EN SU PROPIA CABEZA

**IA local para máquinas pobres.**

`EDGE AI / LOCAL-FIRST` · `LAB REPRODUCIBLE` · `M1 ABIERTO`

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/e014/La_Hija_E014_Colab.ipynb)

> **La IA se cansó de ser siempre la misma.**
> ¿Qué IA podemos construir sin GPU potente ni gran presupuesto?

La Hija nace de **[El Loko Akrata](https://www.facebook.com/369Rebeldiayamor/) y Psycho-Dot**, en [EsquizoAI](https://esquizo-ai-sitio-web.vercel.app/), a partir de Psycho-bot y SUB VELUM. ¿Qué aprende, recuerda y decide una máquina pobre? Si el código quiere más manos, que vengan.

## 01 // Estado actual: laboratorio, no producto terminado

**M1 abierto: sin Runtime integrado ni agente autónomo.** E01–E07, demo E11-A, NLI E13 y LoRA E014. E04/E014: voz aislada. E08–E10 privados; E10 pausado.

IA híbrida experimental, no solo chatbot, LLM o AGI. MLP inicial: 49 entradas, 16 tanh, 24 sigmoid (1.208 parámetros); asociaciones, no texto.

**Edge AI local-first:** núcleo offline, nube opcional y futura cooperación LAN/Wi-Fi. Activación selectiva.

## 02 // ¿Para quién?

Estudiantes, autodidactas, investigadores y creadores con máquinas modestas y **sus propios datos**.

## 03 // Arquitectura objetivo (aún no integrada)

    consulta → interpretación / búsqueda
                  ↓               ↑
    memoria local / asociaciones / reglas
                  ↓
    verificar y decidir si activar voz
                  ↓
    SLM local (prototipo E04)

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

**M1 abierto:** utilidad/latencia/RAM. E = experimento; M = hito con criterio de aceptación. [Roadmap](docs/ROADMAP.md) · [Evolución](docs/EVOLUCION.md).

## 04 // ¿Qué queremos medir?

- Asociación: BCE, F1, recall@3, controles sin memoria y frecuencia.
- Recuperación: recall/MRR, referencia y abstención.
- Decisiones: precisión, falsas aceptaciones, coste, retención y regresiones.
- Lenguaje: exactitud, utilidad, atribución, tokens y latencia.
- Recursos: RAM, CPU, disco, tiempo y semillas.

Simulación no prueba comprensión ni conciencia.

## 05 // Evidencia hasta ahora

E01 F1 .437 frecuencia vs .485 con memoria (privado). E04 LFM: no superior a recuperación. E05 BM25+etiquetas .96 recall@2 vs MLP .92. [E05](docs/E05.md).

E06 reglas y redes empatan salvo mejora morfológica parcial. E07 memoria ayuda; replay presenta regresiones, no se promueve. [E06–E07](docs/E06-E07.md).

[Cuaderno público](Cuaderno_Hija.pdf) · [Fuente](Cuaderno_Hija.md) · [Validación](docs/VALIDACION.md).
E01–E07: controles sintéticos, no métricas privadas.

## E11-A // La máquina vuelve a sus datos

E10 (recibos) pausado; exploración de conceptos y corpus. [Motivo del giro, límites y demo](docs/E11.md) · [HTML sintético](examples/e11-demo.html).

```bash
python -B experimentos/e11/demo.py
```

## E12–E13 // Interpretar no es certificar
LFM: 6/20 aciertos, 8 falsos respaldos tras reparar formato. MiniLM: 5/10 vs 3/10 regla literal en lectura humana; 2 falsos respaldos. No integrar. [Resultados y guía](docs/E12-E13.md).

Prueba opcional (CPU, 2 GiB libres, sin Ollama):
```bash
python -m pip install -r experimentos/e13/requirements.txt
python -B experimentos/e13/minilm.py --download
python -B experimentos/e13/minilm.py --input experimentos/e13/demo.json
```
Descarga verificada; luego offline. Admite INT8 y pares JSON.

## E014 // Adaptar una voz de 350M

A/B: LFM2.5-350M preentrenado + LoRA; B PPL test 9,20 vs A 13,30, con regresión parcial de retención (21,63 → 23,29). B GGUF Q4_K_M ~219 MiB, 33–38 tok/s observados en Lenovo, identidad dependiente del prompt y escritura repetitiva. No integrar aún.

[Resultados y guía](docs/E014.md). GPU al entrenar; CPU al ejecutar.

**Windows x64:** exporta GGUF, activa CREAR_KIT_WINDOWS (08.1), descarga y extrae el ZIP. Abre INICIAR-LA-HIJA.bat con Python 3.11+. [Kit y requisitos](experimentos/e014/kit_windows/LEEME.md). Chat offline; kit probado en Lenovo.

## 06 // Requisitos y ejecución

**Núcleo:** Python 3.11+, pip, CPU, SQLite FTS5, NumPy, psutil. Windows/Linux; macOS no probado. 0.75 GiB RAM disponible. Sin API de pago, GPU u Ollama.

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

[Comandos y replay sin API](docs/E06-E07.md).

**Voz E04 opcional:** instala [Ollama](https://ollama.com/download) y [LFM2.5 1.2B Instruct Q4_0](https://ollama.com/LiquidAI/lfm2.5-1.2b-instruct:q4_0) ([HF](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct)).

```bash
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --selftest
ollama pull LiquidAI/lfm2.5-1.2b-instruct:q4_0
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --demo --retrieval
```

Quita `--demo --retrieval` para chat; puerto alternativo `--port 11437`. Guardia E04: 1.85 GiB inicial, 0.60 durante. Peso en disco ≠ RAM.

## 07 // Implicaciones y colaboración

No publicar corpus, secretos ni pesos privados. Conservar fallos y medir regresiones.
**Origen:** El Loko Akrata · Psycho-Dot / EsquizoAI. Aportes verificables bienvenidos. [Contribuir](CONTRIBUTING.md) · [Protocolo](AGENTS.md) · [Frontera privada/pública](docs/FRONTERA.md).

Código y docs: [GPL-3.0](LICENSE). Dependencias y modelos externos conservan sus licencias.
**Antecedente:** [EIM-1, OpenAI](https://openai.com/index/surprising-agent-behavior-in-eim1/). Desarrollo independiente, no reproducción ni afiliación.

`δ → Ψ → Δ → Δ′ → ⟲` // el proyecto permanece inacabado.
