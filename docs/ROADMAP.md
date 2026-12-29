# LA HIJA // Roadmap M1–M5 · revisión 2 (28/12/2026)

**La meta inmediata: si internet se corta, la conversación continúa.** Una IA personal para máquinas modestas: conversar con continuidad, conocer su contexto autorizado, consultar conocimiento local y aprender a lo largo de sus encuentros. Internet, nube y GPU son recursos opcionales, no condiciones permanentes de funcionamiento. CPU-first, no CPU-only.

Esta revisión cambia el orden de prioridades, no la historia experimental. E01–E014 conservan sus identificadores, resultados y condiciones originales. Los M son hitos de experiencia y capacidades, no nombres de modelos ni pruebas que se declaran aprobadas por una mejora aislada. Ninguno queda cerrado por esta revisión.

## M1 · Conversación local con continuidad (EN CURSO)
Una voz pequeña, coherente, personalizable e informada por una memoria propia y autorizada.
- M1.1 — Voz: comparar modelos congelados y candidatos entrenados (identidad, diálogo, creatividad, coherencia de varios turnos); conservar modelos previos, no adoptar un modelo solo por pérdida baja.
- M1.2 — Memoria: SQLite para datos personales consentidos y procedencia; recuperación textual con FTS5/BM25; contexto de sesión resumido/seleccionado. Permitir revisar, corregir y retirar recuerdos. No confundir una asociación con una memoria factual.
- M1.3 — Integración: runtime coordina memoria, voz y abstención, sin herramientas de acción aún. Ejecutar sin conexión exterior después de instalar los componentes.
- Aceptación propuesta: 20 turnos encadenados, reiniciar y recuperar recuerdos autorizados; banco nuevo de al menos 30 casos (datos exactos, correcciones, ausencias, conversación, creatividad). Comparar voz base, adaptada y con memoria; medir utilidad humana, identidades confundidas, recuerdos inventados, exactitud, RAM libre/pico RSS, latencia fría/caliente y tokens/s. Cero accesos exteriores durante prueba offline; cero recuerdos inventados aceptados por el runtime en casos factuales de control. Registrar línea base y fijar tolerancias de calidad/latencia antes de abrir el test. No declarar M1 hasta probar el conjunto en hardware modesto real y revisar la conversación con una persona.

## M2 · Biblioteca local consultable (PENDIENTE)
No meter todo el conocimiento en pesos. Separar memoria personal de referencias generales. El runtime recupera fragmentos y los entrega a la voz bajo demanda con procedencia, fecha/edición y alcance.
- Primer candidato: [Kiwix y formato ZIM](https://get.kiwix.org/en/faq-items/how-does-kiwix-work/), archivos ya comprimidos e indexados. Comenzar por [Wikipedia española top mini](https://lb.download.kiwix.org/zim/wikipedia/), octubre 2026, ~207 MiB según índice, y [Wikcionario español sin imágenes](https://lb.download.kiwix.org/zim/wiktionary/), septiembre 2026, ~625 MiB. Una biblioteca inicial opcional de ~832 MiB en disco, no en RAM; mini solo contiene introducción/ficha de los artículos seleccionados. Wikipedia es ampliable (all-mini ~3,8 GiB, all-nopic ~12 GiB). Tamaños de catálogo, no mediciones del sistema.
- Probar primero búsqueda local de Kiwix (o lectura directa con libzim) y BM25 de notas personales; limitar número y tamaño de pasajes traídos a contexto. No descomprimir toda Wikipedia ni calcular todos sus embeddings. Si el literal falla en sinónimos/intención, experimentar con expansión de consulta, coocurrencia y embeddings pequeños cuantizados sobre una selección o caché local. Comparar aporte marginal: recall/MRR, tamaño de índice, RAM, latencia, precisión y coste de actualización. No imponer una base vectorial como dependencia mínima.
- La conexión a internet puede ampliar/actualizar fuentes con autorización, comprobar hashes/versiones y conservar capacidad offline si falla. No hacer scraping masivo de fuentes con licencias o accesos no comprobados (incluida RAE); respetar atribución y licencias independientes del código.
- Aceptación: al menos 30 consultas de definición/conocimiento, incluidas fuentes insuficientes y contradicciones; recuperar referencias comprobables offline con el recurso instalado, abstenerse si falta la fuente y medir recursos. Distinguir la respuesta estrictamente local de una consulta online. Probar modo local sin biblioteca instalada, que debe seguir conversando.

## M3 · Laboratorio evolutivo (INVESTIGACIÓN PARALELA; NO CERRADO)
Explorar en vez de forzar una victoria de una técnica. Redes asociativas, memoria, búsquedas, reglas, voces entrenadas, variantes y perturbaciones pueden colaborar o cambiar de rol.
- Entrenamiento como investigación, incluso sin un defecto previo, además de corrección de fallos. Crear ramas y checkpoints aislados, simular encuentros de patrones y rutas con presupuestos y ascendencia registrables; mantener parámetros, contexto y memoria diferenciados. Nunca ejecutar instrucciones procedentes del corpus.
- Aceptación: al menos una mejora repetida y reproducible en utilidad, novedad evaluada o coste, sin regresiones de referencia fuera del límite acordado. Conservar hipótesis rechazadas. Comparar con BM25, reglas, azar y modelos congelados bajo recursos equivalentes; validación para selección, test reservado para conclusión. Las exploraciones sin mejora siguen siendo etapas valiosas, no cierre de hito.

## M4 · Agente local entregable (PENDIENTE)
Runtime que selecciona cuándo recuperar, razonar o activar voz; herramientas pequeñas acotadas (archivos y comandos permitidos), autorización explícita externa al modelo y registro de operaciones. Lab reproducible para importar datos, entrenar, evaluar y revertir versiones; documentación de instalación y permisos.
- Aceptación: otra persona instala e importa sus datos, conversa, recupera conocimiento y usa al menos una herramienta de alcance limitado; pruebas de permisos, abstención, inyección, recuperación tras fallo y rollback. Comparar con invocar siempre la voz; ahorrar sin perder calidad relevante.

## M5 · Cooperación y crecimiento (PENDIENTE)
Nodos independientes pueden ofrecer modelos, biblioteca, experimentos o resultados por LAN/Wi-Fi; nube y GPU opcionales cuando convenga. El dispositivo básico no debe depender de ellos para M1 ni perder sus datos/identidad. Sin autodespliegue de máquinas ni permisos expansivos.
- Aceptación: demostrar dos hosts distintos y relevo verificable con origen, ID, hash, padres, límites e idempotencia; medir curva de tamaño/calidad/coste/latencia y volver a modo local ante una caída. Sin exponer datos privados por defecto.

## Continuidad de hitos
| Roadmap anterior | Revisión 2 |
|---|---|
| M1 validación híbrida | M1 experiencia offline con validación híbrida y memoria |
| M2 activación selectiva | M2 recuperación y biblioteca; selector atraviesa M1/M2/M4 |
| M3 voz especializada | M1 voz como objetivo inmediato; M3 entrenamiento y exploración permanente |
| M4 sistema entregable | M4 herramientas autorizadas, runtime y lab |
| M5 escalabilidad | M5 crecimiento y cooperación real, opcional |

La revisión no cambia ni reinterpreta los resultados históricos y no implica ninguna implementación nueva. [Estatus](../ESTADO.md), [evolución](EVOLUCION.md), [validación](VALIDACION.md).
