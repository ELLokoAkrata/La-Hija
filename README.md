<p align="center"><img src="assets/hija.png" alt="LA HIJA — EsquizoAI: laboratorio CPU, 1208 parámetros" width="100%"></p>

# LA HIJA // IA local para máquinas pobres

`CPU FIRST` · `EXPERIMENTAL` · `CHAT: PROTOTIPO` · `DEMO: SINTÉTICA`

> **La IA se cansó de ser siempre la misma.**
> ¿Qué inteligencia podemos construir sin una GPU potente ni presupuesto para entrenar un gran modelo?

La Hija nace de **[El Loko Akrata](https://www.facebook.com/369Rebeldiayamor/) y Psycho-Dot**, en [EsquizoAI](https://esquizo-ai-sitio-web.vercel.app/). Queremos convertir una limitación material en un problema de ingeniería: qué aprende un sistema pequeño, qué recuerda, qué decide y cuánto le cuesta hacerlo. Si el código quiere más manos, que vengan.

## 01 // ¿Estamos construyendo una IA?

Sí, **un sistema experimental de IA híbrida y modular de alcance específico**. Combina recuperación determinista, aprendizaje automático y una voz lingüística pequeña. Su primera red entrenada es una **MLP asociativa multietiqueta**: 49 entradas, 16 neuronas tanh y 24 salidas sigmoid (1.208 parámetros). Aprende asociaciones, no genera texto. Las políticas de decisión tabulares son módulos separados.

Investigamos cuándo cada componente aporta valor y cuándo no activarlo. El chat con SLM congelado sigue siendo un prototipo; aún no es un agente completo.

## 02 // ¿Por qué y para quién?

Para estudiantes, autodidactas, investigadores y creadores con recursos modestos, que quieran aprender, experimentar y adaptar una IA a **sus propios datos**. Empezamos con lo disponible, sin limitar el crecimiento.

Objetivo: un Runtime local y un Lab para importar datos autorizados, entrenar, evaluar y reproducir experimentos.

## 03 // Anatomía incompleta

    observación / datos
          │
    MLP asociativa + memoria por reglas
          │                           [política III: simulación aparte]
    SLM congelado (prototipo)
          │
    respuesta / decisión
          │
    herramientas locales (horizonte)

**Etapas E01, E02…:** experimentos técnicos. **Milestones M1, M2…:** objetivos de producto con criterios de aceptación. No hay correspondencia uno a uno.

| Etapa | Componente | Estado |
|---|---|---|
| E01 · Asociación | MLP NumPy | Ejecutada |
| E02 · Memoria y consecuencias | Ablación, Q-learning simulado | Ejecutada |
| E03 · El peso del recuerdo | Confianza y verificación con coste | Ejecutada |
| E04 · La voz prestada | SLM congelado y comparación A/B/C | Prototipo ejecutado |
| E05 · El peso de una asociación | Contrastar la red | Ejecutada |

**M1 abierto**, aunque E01–E05 estén ejecutadas. M2 activación selectiva, M3 voz especializada, M4 entregable con herramientas acotadas, M5 escala. [Roadmap](docs/ROADMAP.md) · [Evolución y reentrenamiento](docs/EVOLUCION.md).

## 04 // ¿Qué queremos medir?

| Dimensión | Métricas | Control |
|---|---|---|
| Asociación | BCE, F1, recall@3 | Sin memoria, frecuencia |
| Memoria | Predicciones, pérdida | Historial real, vacío, ajeno |
| Decisiones | Acierto, recompensa, coste | Reglas fijas, cambio de fiabilidad |
| Lenguaje | Exactitud, utilidad, atribución, abstención | SLM solo, recuperación, Hija |
| Recursos | Latencia, tokens, RAM, CPU, disco | Mismas condiciones y semillas |
| Herramientas | Éxito, permisos, recuperación | Entornos autorizados |

Una mejora simulada no prueba comprensión, conciencia ni capacidad general.

## 05 // Evidencia hasta ahora

- E01: 111 pares privados etiquetados léxicamente, grupos separados; F1 test .437 (frecuencia), .474 (sin memoria), .485 (con memoria). Preliminar.
- E02: mundo simulado, 81.1 % acierto con recibo frente a 50.1 % sin él. El entorno favorece la memoria.
- E03: 85.500 decisiones; recompensa .628 inicial, .376 al invertir fiabilidades, .609 tras readaptación.
- E04: 9 respuestas reales LFM2.5 1.2B Q4_0. Recuperación y Hija acertaron el recibo y preservaron la incertidumbre; base inventó una versión. No superioridad demostrada.
- E05: BM25+etiquetas .96 recall@2 vs MLP .92; recibos 4/6 vs MLP 3/6 (piloto). [Resultados y comandos](docs/E05.md).

[Cuaderno público](Cuaderno_Hija.pdf) · [Fuente](Cuaderno_Hija.md) · [Validación](docs/VALIDACION.md).

Los agregados no se reproducen exactamente con pesos demo. Esta usa 180 filas nuevas, 108/36/36. Un ensayo de 12 épocas por variante y semilla produjo F1 de 0–.016: comprueba funcionamiento, no calidad.

## 06 // Ejecutar

Python 3.11 probado. Windows PowerShell: & `.venv\Scripts\Activate.ps1` (si la política lo permite) o ejecutar directamente `.venv\Scripts\python.exe`. Linux/macOS: `source .venv/bin/activate`.

```bash
python -m venv .venv
# Activa el entorno según tu sistema antes de continuar.
python -m pip install -r requirements.txt
python generar_dataset_demo.py
python entrenar.py --selftest
python entrenar.py --max-minutes 2 --epochs 12 --pause 0.1
```

Sustituye RUTA_PILOTO por la carpeta de salida `runs/piloto-YYYYMMDD-HHMMSS`.

```bash
python inferir.py --pilot "RUTA_PILOTO" --id syn-24-00
python etapa2.py --pilot "RUTA_PILOTO"
python etapa3.py --pilot "RUTA_PILOTO"
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --selftest
```

I–III no requieren GPU ni API. IV: instala [Ollama](https://ollama.com/download) y descarga [LFM2.5-1.2B-Instruct Q4_0](https://ollama.com/LiquidAI/lfm2.5-1.2b-instruct:q4_0) ([ficha original en HF](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct)). La autoprueba no lo necesita:

```bash
ollama pull LiquidAI/lfm2.5-1.2b-instruct:q4_0
python hija_chat.py --checkpoint "RUTA_PILOTO/con_memoria-s21.npz" --demo --retrieval
```

Quita `--demo --retrieval` para chat interactivo. `--port 11437` si el puerto 11436 está ocupado. CPU, contexto 1024, hasta 96 tokens, umbral 1.85 GiB disponible y guardia a 0.60 GiB. El archivo del modelo no equivale a su RAM operativa. No se descarga automáticamente ni envía a una API remota.

No subir registros locales: pueden contener datos sensibles. Importador y herramientas: M4. [Validación](docs/VALIDACION.md).

## 07 // Implicaciones y colaboración

En local también hacen falta permisos mínimos, límites y revisión. Conservaremos los resultados negativos.

**Origen:** El Loko Akrata × Psycho-Dot / EsquizoAI. Humanos, agentes y herramientas pueden aportar evidencia. [Contribuir](CONTRIBUTING.md) · [Protocolo](AGENTS.md) · [Frontera privada/pública](docs/FRONTERA.md).

Sin conversaciones, credenciales ni pesos privados. Código y docs: [GPL-3.0](LICENSE). Modelos y dependencias externos conservan sus licencias.

**Antecedente relacionado:** [EIM-1, OpenAI](https://openai.com/index/surprising-agent-behavior-in-eim1/), agentes que entrenaron pequeños modelos con sus textos. Desarrollo independiente, no reproducción ni afiliación.

`δ → Δ → Ψ → Δ′ → ⟲` // el proyecto permanece inacabado.
