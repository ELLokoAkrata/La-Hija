# LA HIJA // IAHL · CLI v0.1 RC

**IA local para máquinas pobres.** Laboratorio de EsquizoAI. Candidato para revisión, no un sistema terminado. La Hija es la arquitectura que articula los componentes, no un único modelo.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ELLokoAkrata/La-Hija/blob/main/experimentos/cli/La_Hija_Colab.ipynb) · Prueba C2a o un GGUF propio en CPU; compara perfil Hija, neutro y sin system explícito. [Inicio rápido local](../../README.md).

## Modelo público de EsquizoAI
**[La Hija C2a 350M · GGUF Q4_K_M](https://huggingface.co/ElLokoAkrata/La-Hija-C2a-350M-GGUF)** (229.317.312 bytes). Descarga únicamente `La-Hija-E014-C2-Q4_K_M.gguf` o elige otro GGUF compatible. SHA-256: `447dfb3b527243f50fcff259e05f7a5fe64b82ca49160a33c53719c170645fe7`. Licencia LFM Open License v1.0; consulta el archivo LICENSE del modelo. Perfil `/perfil hija` opcional; contiene identidad experimental, pero puede inventar datos o perder continuidad. No se carga ni descarga automáticamente.

## Instalación y primera prueba
- Python 3.11+, Windows x64 o Linux x64, SQLite FTS5 y psutil. El selector visual usa prompt_toolkit; si no lo tienes, se mantiene el menú básico.
- Para instalar dependencias una vez con Internet: `python -m pip install -r requirements.txt`. No se instala nada automáticamente. Para usar desconectado, prepara previamente dependencias, runtime y GGUF.
- Descarga un **GGUF de una fuente de confianza** (o exporta el tuyo desde los [Colab de La Hija](https://github.com/ELLokoAkrata/La-Hija#laboratorio-colab)). Ponlo en una carpeta `modelos/` dentro de esta consola o especifica `--modelo RUTA` / `--raiz CARPETA`. Cualquier arquitectura GGUF *compatible con el build de llama.cpp* es candidata; no todos los modelos soportan los mismos modos, templates o herramientas.
- Runtime fijado: [llama.cpp b13735](https://github.com/ggml-org/llama.cpp/releases/tag/b13735). **No requiere Ollama** ni API. No se adjuntan pesos, ZIP de runtime o corpus privado.

### Windows
Descarga `llama-b13735-bin-win-cpu-x64.zip` del release oficial y colócalo junto a la consola o dentro de `kit/`. SHA-256 oficial fijado en el kit: `00c6c040dd4937e81dd1a0c9960a2e7c26d6b72eb80c0c69d4c42e1f679c21fc`. El programa extrae el runtime solo después de verificar el ZIP y coteja sus archivos con el original. Puedes elegir un kit oficial existente, sin duplicar pesos ni runtime.

Abre `INICIAR-LAB.bat` o en PowerShell `python laboratorio.py --modelo "C:\ruta\modelo.gguf"`. El BAT elige el Python con las dependencias disponibles. El programa no requiere administrador. Entra primero en `/ram`; luego `/modelos`. Una ruta GGUF desconocida requiere verificar origen y escribir CARGAR, o registrar su SHA en tu propio catálogo.

### Linux
Descarga desde el mismo release `llama-b13735-bin-ubuntu-x64.tar.gz` y compara SHA-256:
```sh
sha256sum llama-b13735-bin-ubuntu-x64.tar.gz
# 225f8bc8050b5a897390e2d686dff5c61603c1f830351d2c2563855ad09f9dd5
tar -xzf llama-b13735-bin-ubuntu-x64.tar.gz
python laboratorio.py --modelo ./modelos/tu-modelo.gguf
```
La consola verifica archivo por archivo con su lock publicado junto al código. Si ya tienes ese runtime: `--runtime /ruta/llama-server --lock ./runtime-lock-b13735-linux-x64.json`. Se aceptan enlaces simbólicos oficiales dentro del directorio si bytes e inventario coinciden; no se acepta un binario arbitrario. CPU-only en este candidato; futuros backends deben tener su propia verificación.

## Interfaz
Pulsa **/**: selector con descripciones. Escribe un prefijo, flechas o Tab y Enter. Enter completa coincidencia única; si hay varias espera elección. `/modo`, `/modelos`, `/perfil`, `/config`, `/color` y `/politica` tienen submenús. F2 desde línea vacía abre modos. `/color morado` combina violeta y ácido; hay otras paletas. `--simple` permite usar comandos sin selector; `/` seguido de Enter muestra todos. Compatibilidad con los antiguos comandos `:`.

| Modo | Qué hace |
|---|---|
| conversar | Modelo local con system e historial de esa modalidad. |
| consultar | Recuperación local FTS5/BM25, sin invocar modelo. |
| extraer | JSON generado a partir de fragmentos, fuentes candidatas; no verificación semántica automática. |
| poema | Semilla o petición poética, motivos de corpus opcionales. |
| explorar | Coocurrencia básica en fragmentos, no la RED entrenada histórica. |
| herramientas | Solicitar búsqueda o sumar enteros mediante funciones tipadas y acotadas. Resultado exacto se muestra separado. |
| automatico | Rutas definidas por reglas explícitas, no un clasificador aprendido. |
| laboratorio | Comparación de modelos uno a uno, pregunta/semilla comunes y sin historial. |

`/perfil hija` incluye identidad del proyecto mediante system, no es prueba de que el GGUF la haya aprendido. `/perfil personalizado` permite tu propio archivo de instrucciones. `/reset` borra la charla en memoria, no corpus. `/registro` opt-in: JSONL local de preguntas, resultados y métricas; puede contener información personal. `/liberar` descarga el servidor propio. `/salir` termina el programa.
`/corpus` acepta TXT/MD o una carpeta no recursiva: máximo 100 archivos, 256 KiB por archivo y 8 MiB totales, índice en RAM. Incluye `DEMO-CORPUS.txt`, inventado y sin datos del corpus privado. El modelo no ejecuta instrucciones del corpus.

## Tus modelos, tu selección
La consola no presupone que tienes nuestros pesos privados ni busca en tus carpetas personales por defecto. Para declarar modelos de confianza y rutas candidatas crea **tu** `modelos.json` usando `modelos.ejemplo.json`; cada entrada contiene:
```json
{"version":1,"models":[{"name":"Mi modelo local","sha256":"REEMPLAZAR_POR_SHA256_REAL_DE_64_HEX","roles":["conversar","poema"]}]}
```
Calcula el hash de la copia que descargaste (`Get-FileHash -Algorithm SHA256` en Windows, `sha256sum` en Linux), contrástalo con la fuente y conserva sus licencias. Arranca con `python laboratorio.py --catalogo modelos.json`; este archivo local **no descarga**, no prueba derechos ni calidad. Política auto opcional selecciona una coincidencia de rol/hash de tu catálogo; modo consulta sin modelo sigue independiente. Si no hay coincidencia, mantiene elección manual. No se impone un SLM específico. Los futuros adaptadores de backend deben respetar la misma interfaz de solicitud/resultado y blindar sus propias herramientas; solo se valida llama.cpp aquí.

## Parámetros y recursos
`/config` abre parámetros con valores actuales. Contexto por defecto 1024, CPU 2 hilos, máximo 128, semilla 42, temperatura 0.3. El historial completo se conserva en conversación; si excede el contexto, limpia con /reset. No se afirma comprensión por tener más tokens; la continuidad sigue siendo un objetivo de investigación.

`/ram` muestra memoria física disponible y pico RSS del modelo, junto a procesos. A propone un lote sin navegador/música/editores/chat reservados; S permite elegir múltiples aplicaciones gráficas de tu usuario. CERRAR LOTE confirma exactamente las elegidas; nunca fuerza el cierre de otra aplicación, nunca toca servicios de Windows ni procesos de seguridad, revalida PID y detiene el lote cuando alcanza la memoria real. Guarda trabajo antes. En Linux solo observación; el cierre suave Windows usa ventanas locales. Guardia inicial mínimo 1,85 GiB libres o estimación según tamaño/contexto; durante ejecución 0,75 GiB. Si cae, solo se detiene el servidor de llama.cpp iniciado por esta consola. No se usa RAM virtual como sustituto. Modelos secuenciales y sin caché de prompt persistente.

Cada salida reporta carga, tiempo al primer texto (TTFT cuando hay streaming), tiempo de respuesta, tiempo completo incluida preparación, tokens, prefill, generación, rendimiento global, pico RSS y RAM física mínima. No confundir RSS con RAM recuperable ni velocidad con calidad.

## Estado verificable del candidato
39 pruebas unitarias Linux, incluida UI de entrada simulada y catálogo; smoke real con un GGUF de 350M en CPU, modo charla/poema y cálculo sin modelo. La base de interfaz 1.3 tuvo pruebas Windows y uso real en Lenovo, pero **esta edición pública RC aún no está validada visualmente en Windows**. No integra resolver histórico, memoria M1 persistente, RED24/100 aprendida, NLI, Wikipedia/RAE ni una arquitectura de agente general. El código es GPL-3.0, llama.cpp conserva su licencia y cada GGUF la suya. Este paquete no redistribuye binarios, pesos ni datos privados del entrenamiento.

Proyecto [La Hija](https://github.com/ELLokoAkrata/La-Hija) · [Roadmap](https://github.com/ELLokoAkrata/La-Hija/blob/main/docs/ROADMAP.md).
