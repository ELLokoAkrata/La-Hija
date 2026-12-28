# La Hija // Kit de ejecución Windows x64

No es el runtime completo de La Hija: es la voz entrenada en E014, para conversar localmente en terminal. No ejecuta herramientas ni recupera datos de corpus automáticamente.

**Requisitos:** Windows x64, Python 3.11+ instalado ([python.org](https://www.python.org/downloads/windows/)), CPU compatible con la edición oficial de llama.cpp y 1,85 GiB de RAM física disponible antes del arranque (no RAM total). Es una política conservadora del laboratorio, no requisito oficial del modelo. No requiere Ollama, GPU, API ni permisos de administrador.

## Desde Colab
1. Entrena A/B, lee las pruebas, activa EXPORTAR y ejecuta la celda GGUF.
2. Activa CREAR_KIT_WINDOWS y ejecuta su celda. Descarga el ZIP desde el panel Archivos de Colab (o activa DESCARGAR_KIT_WINDOWS).
3. Descomprime todo en una carpeta privada y abre `INICIAR-LA-HIJA.bat`. El primer arranque extrae el ZIP oficial de llama.cpp que trae el paquete; se verifican hashes y RAM. No hay descarga durante el chat.
4. `PROBAR-SIN-IDENTIDAD.bat` carga el mismo GGUF pero no pasa el system. Sirve de control, no modifica los pesos. `/clear` reinicia historial; `/exit` termina.

## Kit manual (sin Colab)
Copia estos cuatro scripts y un GGUF de confianza (solo uno) junto con tu `HIJA-SYSTEM.txt`. Abre `PREPARAR-RUNTIME.bat` una vez para descargar y verificar el ZIP oficial de llama.cpp b13735, luego usa el lanzador. Conserva el ZIP original: en cada arranque se verifica la integridad del runtime extraído y, si existe, el manifiesto del modelo. No se sobrescribe un runtime modificado. Si personalizas la identidad, crea una copia manual independiente y conserva el manifiesto del original.

## Verificación y límites
`python hija_local.py verificar` valida la descarga, el GGUF (si hay manifiesto), identidad y RAM; no ejecuta el modelo. `python hija_local.py iniciar --pregunta "¿Quién eres?"` ejecuta una consulta de prueba. Si la RAM cae por debajo de 0,60 GiB durante el chat, se termina **solo** la instancia iniciada por el kit. No desactives servicios de seguridad ni el guardián.

No publiques tus modelos o datos sin revisar permisos/licencias. Código original GPL-3.0; los pesos derivados conservan la licencia LFM. llama.cpp es una descarga externa con licencia propia. El kit explícitamente no carga checkpoints del optimizador ni instala dependencias globales. Conserva el ZIP de checkpoints por separado. Métricas de carga y generación dependen de cada máquina.
