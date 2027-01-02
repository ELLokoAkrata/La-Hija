<p align="center"><img src="assets/hija.png" alt="LA HIJA — EsquizoAI: laboratorio CPU" width="100%"></p>

# LA HIJA // IAHL

**Inteligencia Artificial Híbrida Local · IA local para máquinas pobres.**

Conversa, consulta tus archivos, explora asociaciones y usa herramientas con modelos pequeños. Elige tu modelo. Funciona offline después de preparar las descargas, sin Ollama ni API de pago.

`CPU-FIRST` · `LOCAL-FIRST` · `CLI v0.1 RC`

**[↓ Descargar herramienta (ZIP)](https://github.com/ELLokoAkrata/La-Hija/archive/refs/heads/main.zip)** · **[↓ Modelo C2a en Hugging Face](https://huggingface.co/ElLokoAkrata/La-Hija-C2a-350M-GGUF)** · [Guía completa](experimentos/cli/README.md)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/cli/La_Hija_Colab.ipynb) **Prueba La Hija sin instalar nada en tu máquina.** CPU de Colab; no entrenamiento.

## 01 // Requisitos

| Qué necesitas | Para empezar |
|---|---|
| Sistema | Windows x64 o Linux x64 |
| CPU | x86-64 compatible con el build oficial llama.cpp b13735; no requiere GPU |
| Python | 3.11+ y pip; SQLite FTS5, psutil, prompt_toolkit |
| RAM libre | Al menos 1,85 GiB antes de cargar C2a; 0,75 GiB durante la ejecución. Modelos mayores pueden requerir más |
| Disco | Recomendamos 1 GB libre para este modelo, runtime y dependencias |
| Internet | Solo para preparar las descargas; luego la consola funciona sin conexión |

C2a: **219 MiB (229 MB)** en disco; ~40–46 tok/s y ~411–423 MiB RSS observados en Lenovo i5-4210U (interfaz previa). No es una garantía.

## 02 // Instala y prueba

### Windows · inicio rápido

1. Instala [Python 3.11+](https://www.python.org/downloads/) y comprueba `python --version`.
2. Descomprime el ZIP de La Hija y abre `La-Hija-main/experimentos/cli`.
3. En esa carpeta, abre una terminal y ejecuta:

```powershell
python -m pip install -r requirements.txt
```

4. Descarga el [runtime oficial Windows x64](https://github.com/ggml-org/llama.cpp/releases/download/b13735/llama-b13735-bin-win-cpu-x64.zip) y deja el ZIP (sin descomprimir) junto a `laboratorio.py`.
5. Crea `modelos/` y coloca ahí el [GGUF C2a](https://huggingface.co/ElLokoAkrata/La-Hija-C2a-350M-GGUF/resolve/de7c72809261b514ccf36480ee6b2fc31ca99c13/La-Hija-E014-C2-Q4_K_M.gguf). 
6. Abre **`INICIAR-LAB.bat`**. También puedes iniciar con `python laboratorio.py`.

### Linux x64 · inicio rápido

Desde `La-Hija-main/experimentos/cli`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p modelos
```

Descarga el [runtime Linux oficial](https://github.com/ggml-org/llama.cpp/releases/download/b13735/llama-b13735-bin-ubuntu-x64.tar.gz) y el [GGUF C2a](https://huggingface.co/ElLokoAkrata/La-Hija-C2a-350M-GGUF/resolve/de7c72809261b514ccf36480ee6b2fc31ca99c13/La-Hija-E014-C2-Q4_K_M.gguf). Pon el tar.gz junto a `laboratorio.py` y el GGUF en `modelos/`. [Verifica hashes](experimentos/cli/README.md):

```bash
tar -xzf llama-b13735-bin-ubuntu-x64.tar.gz
python laboratorio.py
```

### Tu primera sesión

- Escribe `/ram` para comprobar memoria. Vuelve con Enter.
- Escribe `/modelos` y selecciona el GGUF. Compara el SHA-256 con la ficha en HF y escribe `CARGAR` solo si coincide.
- `/perfil hija` añade la identidad del proyecto; `/perfil neutro` utiliza instrucciones generales.
- Si pide kit Windows, elige la carpeta del ZIP oficial.
- Escribe una pregunta: «¿Quién eres y qué puedes hacer sin internet?».

**/** muestra comandos, Tab/flechas y Enter eligen; F2 cambia modo. `/color morado`, `/liberar`, `/salir`.

## 03 // Usa el modelo que quieras

Usa cualquier GGUF compatible con el build fijado. Verifica origen y hash. Ponlo en `modelos/` o usa:

```bash
python laboratorio.py --modelo "ruta/a/mi-modelo.gguf"
```

Elígelo en `/modelos`. `/comparar` ejecuta modelos secuencialmente; [catálogo local](experimentos/cli/README.md#tus-modelos-tu-selección) para asignar roles. No hay descargas automáticas.

## 04 // Qué puedes hacer

| Modo o comando | Función |
|---|---|
| `/modo conversar` | Chat local con historial de sesión y voz elegida |
| `/corpus` + `/modo consultar` | Indexa TXT/MD y recupera fragmentos con BM25/FTS5, sin modelo |
| `/modo explorar` | Coocurrencia entre los fragmentos |
| `/poema fuego y memoria` | Generación creativa |
| `/modo extraer` | JSON desde fragmentos; formato no garantiza verdad |
| `/calcular 19+58` | Cálculo exacto sin LLM |
| `/modo herramientas` | Llamadas acotadas a funciones permitidas |
| `/modo automatico` | Selección mediante reglas explícitas |
| `/modo laboratorio` | Comparación reproducible de modelos |

`/config` permite variar semilla, temperatura, hilos, contexto y límite de generación. Mide latencia, TTFT, tokens/s, RSS y RAM. `/reset` limpia historial; registro local opt-in.

**Estado:** RC experimental; 39 pruebas Linux, smoke CPU real; Windows RC pendiente. Puede alucinar o perder contexto. Memoria persistente e integración completa pendientes. [Resultados](experimentos/cli/RESULTADOS.md).

## Laboratorio Colab

| Cuaderno | Qué permite | Abrir |
|---|---|---|
| **La Hija · uso inmediato** | C2a o GGUF propio, modos, perfiles y CPU | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/cli/La_Hija_Colab.ipynb) |
| E014-A/B (histórico) | Entrenar y exportar tu voz | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/e014/La_Hija_E014_Colab.ipynb) |
| E014-C1 (histórico) | Diagnóstico de inferencia | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/e014/La_Hija_E014_C1_Inferencia.ipynb) |

## Historia y desarrollo

[Historia y experimentos E01–E014](docs/HISTORIA.md) · [Cuaderno técnico](Cuaderno_Hija.pdf) · [Roadmap](docs/ROADMAP.md) · [Estado](ESTADO.md) · [Contribuir](CONTRIBUTING.md).

IAHL es un nombre de trabajo, no una categoría científica establecida. No todos los módulos históricos están integrados.

Nacida de El Loko Akrata y Psycho-Dot en [EsquizoAI](https://esquizo-ai-sitio-web.vercel.app/), a partir de Psycho-bot y SUB VELUM. [GPL-3.0](LICENSE) para código y documentación; [C2a](https://huggingface.co/ElLokoAkrata/La-Hija-C2a-350M-GGUF) utiliza LFM Open License v1.0. Proyecto independiente.

`δ → Ψ → Δ → Δ′ → ⟲`
