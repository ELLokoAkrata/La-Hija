# Protocolo de distribución // dos espacios
La distribución es un checkout independiente, no una sincronización del laboratorio. El laboratorio privado contiene datos de usuario, fuentes, trazas, prompts de sesión, checkpoints, configuración de máquina, experimentos y cuaderno acumulativo. El candidato público contiene código portable, interfaces, pruebas, generador independiente de datos sintéticos, assets propios y documentos revisados. Nunca copiar la carpeta privada completa ni usar sus pesos como demo.

| Objeto | Privado | Público permitido |
|---|---|---|
| Datos | Textos/recibos originales, etiquetas y particiones | Esquema y datos sintéticos nuevos; agregado revisado |
| Pesos | Checkpoints/adaptadores de datos propios | Algoritmo de entrenamiento; pesos sintéticos solo mediante revisión explícita |
| Logs | JSON, Markdown, comandos y rutas de la máquina | Ejemplo sintético o resultado agregado sin identificadores; no logs originales |
| Código | Adaptaciones/puentes específicos | Código genérico con rutas y opciones parametrizadas |
| Documentación | Cuaderno técnico completo, handoff operativo | Cuaderno público independiente, roadmap y controles reproducibles |
| Secretos | Mantener fuera de repos y registros | Nunca |

## Flujo de promoción
1. Desarrollar cambios genéricos en el candidato público; el laboratorio consume el código con datos privados externos. Las adaptaciones y evidencia de la máquina quedan privadas.
2. Generar/actualizar una lista positiva de archivos distribuibles; incluir solo archivos revisados explícitamente. No ejecutar git add . sin revisar. El gitignore es defensa secundaria, no autorización.
3. Ejecutar pruebas con corpus sintético y comprobación de documentación; la prueba real con corpus privado no sustituye la prueba pública.
4. Auditar el índice Git: python -B auditar_publicacion.py. Detecta rutas no autorizadas, archivos ausentes, enlaces/nodos especiales, archivos no permitidos y patrones comunes de secretos/rutas privadas. El script no demuestra ausencia total de información sensible: revisar también diffs, texto, metadatos y contenidos de binarios.
5. Crear un ZIP solo a partir del árbol staged aprobado (git write-tree / git archive). Inspeccionar inventario y hashes; no empaquetar el directorio de trabajo ni sincronizar por espejo. 
6. Aprobar con usuario nombre/visibilidad/licencia/revisión antes de primer push. Para siguientes releases hacer diff contra el último publicado, volver a probar, auditar y pedir autorización de publicación donde corresponda. CI verifica pruebas y lista positiva, no despliega automáticamente.
7. Si aparece dato sensible, detener distribución, corregir en candidato, rotar credenciales si se expusieron y analizar historial. Nunca corregir borrando el registro privado original.

Resultados experimentales pueden publicarse solo como agregados examinados y claramente identificados como no reproducibles con la demo sintética original; el público puede reproducir los procedimientos con sus propios datos.

E06–E07 incorporan un único checkpoint **sintético** de E06-III para reproducir la transferencia, con SHA256 exacto exigido en auditoría. Los pesos privados siguen excluidos. Las respuestas de la visita son sintéticas y registradas, no conversaciones personales.

E014-A/B: el Colab público contiene procedimiento, explicaciones y ejemplos sintéticos independientes. No utiliza ni distribuye corpus original, identificadores sensibles, prompts de sesión, notebooks ejecutados privados, logs, pesos base ni adaptadores privados. La licencia de código GPL-3.0 no se extiende a los pesos de LiquidAI; el usuario debe comprobar la licencia LFM 1.0 antes de redistribuir derivados. Si utiliza Colab con datos propios, el envío a ese servicio es una decisión informada del usuario.

## Biblioteca general (propuesta M2)
Los archivos ZIM de fuentes externas son recursos opcionales descargados por el usuario con sus propias licencias y atribuciones; no se distribuyen dentro del repo y no se mezclan con el corpus personal. Un índice o una caché de pasajes no cambia los derechos de los textos. No enviar memorias personales a búsquedas externas sin autorización. Las fuentes se versionan; el modo offline debe seguir funcionando con la última copia disponible.
