<p align="center"><img src="assets/hija.png" alt="LA HIJA — EsquizoAI: laboratorio CPU" width="100%"></p>

# LA HIJA: LA MÁQUINA QUE NO CABÍA EN SU PROPIA CABEZA

**IA local para máquinas pobres.**

`EDGE AI / LOCAL-FIRST` · `LAB REPRODUCIBLE` · `M1 ABIERTO`

> **La IA se cansó de ser siempre la misma.**
> ¿Qué IA podemos construir sin GPU potente ni gran presupuesto?

La Hija nace de **[El Loko Akrata](https://www.facebook.com/369Rebeldiayamor/) y Psycho-Dot**, en [EsquizoAI](https://esquizo-ai-sitio-web.vercel.app/), a partir de Psycho-bot y SUB VELUM. ¿Qué aprende, recuerda y decide una máquina pobre? Si el código quiere más manos, que vengan.

## 01 // Estado actual: laboratorio, no producto terminado

**La Hija todavía no es un Runtime integrado ni un agente autónomo. M1 sigue abierto.** Hoy se pueden ejecutar E01–E07 y una demo sintética de E11-A como experimentos separados, más un prototipo de chat E04 con SLM opcional. E08–E10 se mantienen como investigación privada, E10 pausado. No hay chat integrado con E06–E07, importador ni herramientas autónomas.

Estamos construyendo un sistema experimental de IA híbrida. La IA no se limita a un chatbot, un LLM o una AGI. Primera MLP asociativa: 49 entradas, 16 tanh, 24 sigmoid (1.208 parámetros); predice asociaciones, no texto.

¿Por qué movilizar un modelo generalista enorme para resolver un problema delimitado? ¿Qué podemos aprender de otro modelo sin depender de él cada vez? **Objetivo Edge AI local-first:** núcleo sin Internet; nube opcional. Cooperación LAN/Wi-Fi (mesh) aún futura. Activar solo componentes que aporten valor.

## 02 // ¿Para quién?

Estudiantes, autodidactas, investigadores y creadores con recursos modestos que quieran construir IA con **sus propios datos**.

## 03 // Arquitectura objetivo (aún no integrada)

    consulta → interpretación / búsqueda
                  ↓               ↑
    memoria local / asociaciones / reglas
                  ↓
    verificar y decidir si activar voz
                  ↓
    SLM local (prototipo E04)

Arquitectura objetivo; aún no integrada.

| Etapa | Componente |
|---|---|
| E01 | MLP asociativa |
| E02 | Memoria y consecuencias, Q-learning simulado |
| E03 | Confianza y decisión con coste |
| E04 | La voz prestada, chat SLM |
| E05 | Recuperación frente a asociaciones |
| E06 | Clasificar ruta y campo de consulta |
| E07 | Memoria incremental y ajuste con replay |
| E11-A | Explorador de relaciones; demo sintética, no runtime integrado |

**M1 abierto:** validar utilidad/latencia/RAM. E = etapa experimental; M = milestone con criterio de aceptación. M2 activación selectiva, M3 voz especializada, M4 entregable y herramientas, M5 escala. [Roadmap](docs/ROADMAP.md) · [Evolución](docs/EVOLUCION.md).

## 04 // ¿Qué queremos medir?

- Asociación: BCE, F1, recall@3, controles sin memoria y frecuencia.
- Recuperación: recall/MRR, referencia y abstención.
- Decisiones: precisión, falsas aceptaciones, coste, retención y regresiones.
- Lenguaje: exactitud, utilidad, atribución, tokens y latencia.
- Recursos: RAM, CPU, disco, tiempo y semillas.

Simulación no prueba comprensión ni conciencia.

## 05 // Evidencia hasta ahora

E01 F1 .437 frecuencia, .474 sin memoria, .485 con memoria (datos privados). E02 mundo simulado 81.1% con recibo vs 50.1% sin él. E03 recompensa .628 → .376 → .609. E04 9 respuestas reales LFM, sin superioridad sobre recuperación.
E05 BM25+etiquetas .96 recall@2 vs MLP .92; recibos 4/6 vs MLP 3/6. [E05](docs/E05.md).

E06-I/II reglas y redes empatan; III la MLP mejora variantes morfológicas, no paráfrasis semánticas nuevas. E07 memoria guardada 34/60 vs 24/60 base; E07-II replay+memoria 49/54 vs 38/54 memoria, pero tres errores en regresión histórica que impiden promover el nuevo modelo. [E06–E07: resultados, límites y comandos](docs/E06-E07.md).

[Cuaderno público](Cuaderno_Hija.pdf) · [Fuente](Cuaderno_Hija.md) · [Validación](docs/VALIDACION.md).
E01–E07 incluyen controles sintéticos, no reproducen métricas privadas.

## E11-A // La máquina vuelve a sus datos

E10 (recibos) queda pausado; exploramos rutas entre conceptos y corpus. [Motivo del giro, límites y demo](docs/E11.md) · [HTML sintético](examples/e11-demo.html).

```bash
python -B experimentos/e11/demo.py
```

## 06 // Requisitos y ejecución

**Necesario:** Python 3.11+, pip, CPU, SQLite FTS5, NumPy y psutil. Windows/Linux; macOS no verificado. RAM disponible mínima 0.75 GiB (no RAM total). Sin GPU, API de pago ni Ollama para el laboratorio.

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

Sustituye RUTA_PILOTO por la carpeta creada en runs/piloto-*.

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

Smoke comprueba funcionamiento; la ejecución completa repite el banco. Resultados en runs/. [Comandos y replay](docs/E06-E07.md). E07 reproduce la respuesta registrada, sin API.

**Opcional, solo para voz E04:** instala [Ollama](https://ollama.com/download) y [LFM2.5 1.2B Instruct Q4_0](https://ollama.com/LiquidAI/lfm2.5-1.2b-instruct:q4_0) ([HF](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct)).

```bash
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --selftest
ollama pull LiquidAI/lfm2.5-1.2b-instruct:q4_0
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --demo --retrieval
```

Quita `--demo --retrieval` para chat E04 interactivo. `--port 11437` si 11436 está ocupado. Umbral inicial 1.85 GiB libre, guardia 0.60 GiB. Peso en disco ≠ RAM operativa. Sin descarga o API remota automática.

## 07 // Implicaciones y colaboración

No publicar registros, conversaciones, credenciales ni pesos privados. Conservar resultados negativos y evaluar regresiones.
**Origen:** El Loko Akrata · Psycho-Dot / EsquizoAI. Humanos, agentes y herramientas pueden contribuir. [Contribuir](CONTRIBUTING.md) · [Protocolo](AGENTS.md) · [Frontera privada/pública](docs/FRONTERA.md).

Código y docs: [GPL-3.0](LICENSE). Dependencias y modelos externos conservan sus licencias.
**Antecedente relacionado:** [EIM-1, OpenAI](https://openai.com/index/surprising-agent-behavior-in-eim1/). Desarrollo independiente, no reproducción ni afiliación.

`δ → Ψ → Δ → Δ′ → ⟲` // el proyecto permanece inacabado.
