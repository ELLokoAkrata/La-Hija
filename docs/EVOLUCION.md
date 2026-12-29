# Decidir cuándo aprender // protocolo de evolución
No reentrenar automáticamente de cualquier conversación. Entrenar también puede ser una investigación exploratoria, no solo una corrección: crear una candidatura aislada y preservar los modelos anteriores. Trabajar como un equipo de ingeniería con datos y componentes versionados.

## Diagnóstico antes de actuar
| Observación | Respuesta preferente | Control |
|---|---|---|
| Dato nuevo o cambiado | Actualizar registro/memoria/índice | Consulta de dato exacto y fecha |
| Recuperación no encuentra datos | Reparar carga, etiquetas, ranking o índice | Recall de recuperación y referencias |
| Relaciones erróneas repetidas | Evaluar reentrenar MLP con pares corregidos/autorizados | F1/BCE y utilidad en consultas nuevas |
| Voz no sigue instrucciones o estilo sistemáticamente | Primero prompt/contexto; evaluar fine-tuning ligero del SLM si persiste | Prueba ciega con modelo congelado y regresiones |
| Selección de herramientas/memoria falla | Revisar selector/política, reentrenar solo componente pertinente | Acierto, coste, abstención, efectos |
| Capacidad/latencia insuficiente | Optimizar contexto, cuantización, rutas y modelo; no asumir que entrenar ayuda | Perfil RAM/CPU, p50/p95, calidad |

Registrar incidencias con origen, corrección humana o evidencia, tipo, fecha, versión y consecuencia; los logs brutos no son dataset. Minimizar/cuidar permisos y datos sensibles. No admitir nuevas muestras sin revisión de calidad, procedencia, licencias, deduplicación y separación por grupo. No inspeccionar test para decidir hiperparámetros; ante contaminación, crear un test nuevo.

## Disparadores
Revisar al detectar acumulación de errores reproducibles de un mismo tipo, drift medible, corrección de datos, incremento significativo de corpus o demanda de usuarios. Por ahora no hay umbrales estadísticos aprobados; establecerlos en M1 con línea base, volumen y coste del error. No reentrenar por un fallo aislado. Abrir hipótesis y decidir si basta configuración o datos.

## Ciclo de versión
1. Congelar referencia: versión dataset, esquema/etiquetas, hash, particiones, checkpoint, modelo base/quantización y licencia, código/commit, ambiente y ejecución.
2. Crear candidatura aislada; guardar dataset/transformaciones/hiperparámetros/semillas y presupuesto del entrenamiento. Fine-tuning adapta pesos seleccionados o adaptadores de un modelo preentrenado; no equivale a añadir un recuerdo.
3. Evaluar sin tocar el entrenamiento de prueba: misma versión de test y controles, casos anteriores y nuevos, exactitud, utilidad, seguridad, latencia, RAM y almacenamiento.
4. Decidir explícitamente con criterios previos; conservar resultados malos. Revisión humana antes de cambiar pesos activos, publicar o activar acciones externas. No desplegar por una sola métrica.
5. Promover candidato con manifiesto, mantener versiones anteriores y procedimiento de rollback. Medir salud después del cambio. Si falla, regresar versión y diagnosticar.
6. Actualizar ESTADO/HANDOFF/cuaderno y registrar el run. Auditar frontera privada/pública antes de generar release.

El usuario puede ejecutar entrenamiento con sus propios datos localmente. El proyecto entrega algoritmos y formatos, no conversaciones del laboratorio ni pesos entrenados con ellas.

E07 aporta memoria incremental con asociaciones aprobadas; E07-II contrasta fine-tuning solo nuevo y replay. Mejora nueva prueba pero regresión histórica: no promover hasta superar guardia de evaluación. La máquina pobre es objetivo de despliegue; entrenamiento externo solo con datos autorizados y métricas separadas.

E13: cambiar el formato mejoró la validez de la salida, no su calidad. Una puntuación NLI alta no autoriza certificar. Contrastar fuentes, límites del modelo y revisión humana; no reentrenar automáticamente por una discrepancia.

E014-A/B: el adaptador A se conserva; B usa replay y un límite previo de regresión de pérdida de validación (+0,15 nats) con objetivo conversacional. En prueba, la retención todavía empeora parcialmente. Mantener candidatos separados; comparar system prompt con/sin LoRA y con/sin evidencia recuperada, revisar salidas y efectos de cuantización antes de promover. Un objetivo predictivo no reemplaza la revisión de utilidad. [E014](E014.md).

Roadmap revisión 2: priorizar la conversación y memoria personal (M1). Las ramas de entrenamiento y perturbación de M3 pueden explorar estructuras nuevas con recursos acotados y evaluación separada. Una actualización de información no requiere cambiar pesos: consultar y versionar fuentes locales (M2), sin cargar ni vectorizar integralmente la biblioteca de entrada. La actualización de voz, memoria personal, referencias y políticas son cambios distintos.
