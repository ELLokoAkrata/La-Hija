<p align="center"><img src="assets/hija.png" alt="LA HIJA — EsquizoAI: laboratorio CPU" width="100%"></p>

# LA HIJA: LA MÁQUINA QUE NO CABÍA EN SU PROPIA CABEZA

**IA local para máquinas pobres.**

`EDGE AI / LOCAL-FIRST` · `LAB REPRODUCIBLE` · `M1 ABIERTO`

> **La IA se cansó de ser siempre la misma.**
> ¿Qué IA podemos construir sin GPU potente ni gran presupuesto?

La Hija nace de **[El Loko Akrata](https://www.facebook.com/369Rebeldiayamor/) y Psycho-Dot**, en [EsquizoAI](https://esquizo-ai-sitio-web.vercel.app/), a partir de Psycho-bot y SUB VELUM. ¿Qué aprende, recuerda y decide una máquina pobre? Si el código quiere más manos, que vengan.

## 01 // Estado actual: laboratorio, no producto terminado

**La Hija todavía no es un Runtime integrado ni un agente autónomo. M1 sigue abierto.** Experimentos ejecutables E01–E07, demo E11-A y prueba opcional E13. E04 es chat SLM aislado. E08–E10 privados; E10 pausado.

Estamos construyendo un sistema experimental de IA híbrida. La IA no se limita a un chatbot, un LLM o una AGI. Primera MLP asociativa: 49 entradas, 16 tanh, 24 sigmoid (1.208 parámetros); predice asociaciones, no texto.

¿Por qué movilizar un modelo enorme para un problema delimitado? **Edge AI local-first:** núcleo sin Internet; nube opcional. Cooperación LAN/Wi-Fi futura. Activar solo componentes útiles.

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

| Etapa | Componente |
|---|---|
| E01 | MLP asociativa |
| E02 | Memoria y consecuencias, Q-learning simulado |
| E03 | Confianza y decisión con coste |
| E04 | La voz prestada, chat SLM |
| E05 | Recuperación frente a asociaciones |
| E06 | Clasificar ruta y campo de consulta |
| E07 | Memoria incremental y ajuste con replay |
| E11-A | Explorador de relaciones; demo sintética |
| E12–E13 | Diagnóstico semántico; MiniLM opcional aislado |

**M1 abierto:** utilidad/latencia/RAM. E = experimento; M = milestone con criterio de aceptación. [Roadmap](docs/ROADMAP.md) · [Evolución](docs/EVOLUCION.md).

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
E01–E07 incluyen controles sintéticos, no reproducen métricas privadas.

## E11-A // La máquina vuelve a sus datos

E10 (recibos) queda pausado; exploramos rutas entre conceptos y corpus. [Motivo del giro, límites y demo](docs/E11.md) · [HTML sintético](examples/e11-demo.html).

```bash
python -B experimentos/e11/demo.py
```

## E12–E13 // Interpretar no es certificar
LFM: 6/20 aciertos, ocho falsos respaldos tras reparar formato. MiniLM NLI: 5/10 frente a 3/10 de regla literal en lectura humana; dos falsos respaldos. No se integra al runtime. [Resultados y guía](docs/E12-E13.md).

Prueba opcional para personas o agentes (CPU, 2 GiB libres, sin Ollama):
```bash
python -m pip install -r experimentos/e13/requirements.txt
python -B experimentos/e13/minilm.py --download
python -B experimentos/e13/minilm.py --input experimentos/e13/demo.json
```
Descarga verificada; luego offline. Admite INT8, pares de textos y JSON.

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

[Comandos y replay sin API](docs/E06-E07.md).

**Opcional, solo para voz E04:** instala [Ollama](https://ollama.com/download) y [LFM2.5 1.2B Instruct Q4_0](https://ollama.com/LiquidAI/lfm2.5-1.2b-instruct:q4_0) ([HF](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct)).

```bash
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --selftest
ollama pull LiquidAI/lfm2.5-1.2b-instruct:q4_0
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --demo --retrieval
```

Quita `--demo --retrieval` para chat; puerto alternativo `--port 11437`. Guardia E04: 1.85 GiB inicial, 0.60 durante. Peso en disco ≠ RAM.

## 07 // Implicaciones y colaboración

No publicar registros, conversaciones, credenciales ni pesos privados. Conservar resultados negativos y evaluar regresiones.
**Origen:** El Loko Akrata · Psycho-Dot / EsquizoAI. Humanos, agentes y herramientas pueden contribuir. [Contribuir](CONTRIBUTING.md) · [Protocolo](AGENTS.md) · [Frontera privada/pública](docs/FRONTERA.md).

Código y docs: [GPL-3.0](LICENSE). Dependencias y modelos externos conservan sus licencias.
**Antecedente relacionado:** [EIM-1, OpenAI](https://openai.com/index/surprising-agent-behavior-in-eim1/). Desarrollo independiente, no reproducción ni afiliación.

`δ → Ψ → Δ → Δ′ → ⟲` // el proyecto permanece inacabado.
