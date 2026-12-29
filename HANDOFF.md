# Handoff público · volumen 01
Adaptación inicial: copia independiente de algoritmos de etapas I–III. Corpus de ejemplo generado desde cero, rutas parametrizadas, no datos ni pesos originales incluidos. Las mediciones privadas se describen solo de manera agregada. README, PDF y revisión antes de publicación.

Smoke test sintético real: cadena de etapas I–III y una inferencia completadas. Dataset 180 (108/36/36); 12 épocas por variante/semilla, seis checkpoints; F1 casi nulo en ensayo corto, no se afirma calidad. Artefactos en tmp/smoke-20261225 (ignorados). Cuaderno público de 6 páginas visualmente revisado; el original privado permanece intacto.

Etapa IV: primeras nueve respuestas reales con SLM congelado, asociaciones y selección de recibos por reglas. Los agregados se publican como evidencia preliminar, no superioridad. M1 abierto y roadmap M1–M5, protocolo de evolución y frontera privada/pública definidos; no publicación.

25/12/2026: primer release de E01–E04 autorizado con GPL-3.0. Referencia EIM-1 contextual, sin afiliación. Candidato auditado: solo código, documentación y recursos propios/sintéticos. M1 abierto; E05 propuesta, no ejecutada.

25/12/2026: lanzamiento inicial 03542d2 en main. GitHub Actions #1 completó con éxito en runner Linux. No equivale a inferencia real del SLM en CI; M1 abierto.

26/12/2026: E05-R/A reales, 30 consultas y 24 llamadas. Banco sintético, resultados agregados y procedimiento portable; pesos y etiquetas privados excluidos. BM25+etiquetas iguala recuperación anterior; MLP no mejora. E06 propuesta; M1 abierto. Cuaderno público v0.7 y docs/E05.md.

26 dic. 2026: E06–E07 publicables como laboratorios sintéticos. E06-I/II no mejora clasificador; E06-III utilidad morfológica parcial. E07 visita registrada y memoria, E07-II ajuste con replay mejora nueva prueba, pero aumenta errores históricos: mantener sombra. Código y datos reproducibles, checkpoint sintético con hash y lista positiva. No integrar ni publicar datos privados. M1 abierto.

## E11-A · candidato público
No mezclar con el laboratorio privado ni promover E10. Demo en experimentos/e11; resultados sintéticos en examples/e11-demo.*; límites y giro en docs/E11.md. Se probaron 8 controles y el uso opcional de checkpoint sintético en nube. Verificar en Lenovo antes de proclamar rendimiento local. Publicación requiere auditoría y revisión explícita.

27/12/2026 · E12–E13: publicación autorizada de agregados y herramienta NLI opcional con cuatro casos sintéticos nuevos. Inferencia FP32 e INT8 en CPU nube comprobada; no se incluyen bancos privados, pesos, ni scripts completos de experimentos anteriores. E13-V: 10 tarjetas evaluadas; MiniLM 5/10, regla 3/10; dos falsos respaldos, uno con puntuación 87,4 %. No integrar. M1 abierto.

27/12/2026 · E014-A/B: pilotos autorizados de adaptación LoRA de LFM2.5-350M. B mejora pérdida conversacional de test y degrada parcialmente retención de A. E4 cumple criterio de validación; exportación GGUF y primera ejecución Lenovo comprobadas; respuesta creativa repetitiva. Colab público independiente con corpus sintético y procedimiento para datos propios; no contiene corpus original, pesos ni adaptadores privados. Ver docs/E014.md. Próxima hipótesis: integrar selectivamente la voz y evaluar con recuperación real en banco reservado. M1 abierto; no activar B por defecto.

27/12/2026 · Kit Windows E014: sección 08.1 opcional tras exportación, paquete local con un GGUF elegido, system, manifiesto, scripts de inicio/control y ZIP oficial de llama.cpp. Sin corpus ni checkpoints; conservar estos por separado. Descarga oficial comprobada, 52 archivos extraídos y modificación rechazada en Linux; siete controles de fixtures. Celda de empaquetado ejecutada en Linux con GGUF simulado y ZIP oficial; hashes y contenido comprobados. Lenovo: descarga y preparación BAT verificadas, B real genera 44,2 tok/s y sale 0 (2,05 GiB disponibles); BAT con y sin identidad cargan y salen 0, sin generar en esos dos ensayos. Los lanzadores se corrigieron para priorizar python sobre py tras bloqueo del acceso a Python de Store. No se volvió a ejecutar todo el notebook en GPU. M1 abierto.

## 28/12/2026 · Roadmap revisión 2
Prioridad experiencia cotidiana sin internet; M1 conversación+memoria, M2 biblioteca local, M3 evolución/entrenamiento, M4 agente, M5 cooperación. Mismas etapas y resultados históricos. Cambio documental solo; no incorpora capacidades, datos, seguridad ni resultados privados nuevos. Ver docs/ROADMAP.md.

29/12/2026 · E014-C1: nuevo cuaderno didáctico separado de A/B, tres perfiles de inferencia, modelo público o adaptador del lector. Smoke CPU en Colab real (3 salidas, ZIP comprobado); CI sin descarga de modelos. Historial A/B intacto. No se distribuyen pesos ni datos de candidatos privados. M1 abierto.

29/12/2026 · Cuaderno v0.14.1: conserva historial v0.13, añade anatomía de red/selector/política, recuperación y MiniLM, LFM/LoRA, cuantización y C1, ejemplos didácticos y diccionario de 100 entradas. 38 páginas revisadas, comprobación documental y sello actualizados. No incorpora datos, pesos ni resultados de candidatos privados C2/C3; no cambia M1 ni ejecuta inferencia.
