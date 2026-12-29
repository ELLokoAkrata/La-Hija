# LA HIJA
## Cuaderno público de investigación · v0.14.1
**EsquizoAI / El Loko Akrata × Psycho-Dot**
IA local para máquinas pobres
**Edición 29/12/2026 · La máquina que no cabía en su propia cabeza.**

> La inteligencia artificial no se reduce a un chatbot, un LLM ni una AGI.

### ¿Estamos construyendo una IA?
Sí: un sistema experimental de inteligencia artificial especializado. El primer componente es una red neuronal asociativa entrenada con ejemplos. Otro aprende acciones mediante recompensas. Hay prototipos aislados de voz con SLM congelado y adaptado con LoRA. No hay un agente autónomo integrado.
La cuestión que nos interesa es cuánto podemos construir y verificar en una máquina modesta, sin una GPU dedicada y sin que cada experimento dependa de una API de pago. No pretendemos competir con un modelo de frontera. Queremos estudiar cómo se construye un comportamiento a partir de datos, memoria, decisiones y consecuencias.
### ¿Para quién?
Estudiantes, personas autodidactas, creadores e investigadores con recursos computacionales limitados. Quienes quieran ver los cálculos, modificar las condiciones y repetir el resultado. El proyecto nace de El Loko Akrata y Psycho-Dot; otras personas, agentes y herramientas pueden participar mediante aportes verificables.
> δ → Δ → Ψ → Δ′ → reentrada. Una transformación altera las condiciones de la siguiente.
### Cómo leer este cuaderno
El primer bloque conserva la historia experimental (01–16). El segundo (17–28) abre los componentes y sigue los cálculos desde la entrada hasta la respuesta. Puedes estudiar la anatomía sin ejecutar un modelo, y luego reproducir los laboratorios públicos. El diccionario ampliado (G1–G6, páginas 33–38) reúne conceptos de toda la investigación y señala dónde estudiarlos.
### Condiciones de honestidad
Una simulación puede medir una hipótesis, pero no es una demostración de comprensión ni conciencia. Separaremos el código ejecutado, las inferencias y los objetivos pendientes. La distribución de ejemplo emplea un corpus sintético nuevo; no contiene conversaciones ni pesos privados.
---PAGE---
# 01 · Qué estamos construyendo
## Arquitectura modular
| Módulo | Estado |
|---|---|
| Asociación: conceptos | Implementado y entrenado. |
| Memoria: contexto anterior | Contrastado con ablación. |
| Decisión: confianza y coste | Entrenada en entorno simulado. |
| Lenguaje: voz SLM | E04 congelado; E014 LoRA, pilotos aislados. |
| Acción: herramientas acotadas | Horizonte de largo plazo. |
La red asociativa tiene 49 entradas (24 conceptos presentes, 24 de historial y un indicador de linaje), 16 neuronas ocultas con tanh y 24 salidas sigmoid. Cuenta con 1.208 parámetros: 49 × 16 + 16 + 16 × 24 + 24.
Cada salida estima la presencia de un concepto. Un valor alto no significa que el concepto sea verdadero, ni que la máquina comprenda su significado. La red aprende asociaciones estadísticas y no genera texto.
La política de decisión se estudia aparte. A partir de observaciones elige una acción y actualiza una tabla de valores según la recompensa. En la tercera etapa puede confiar en una pista, ignorarla o consultar evidencia pagando un coste. Todavía no existe integración funcional entre todas estas partes.
## Qué mediremos
- Predicciones: pérdida BCE, F1 y recall@3, respecto a referencias simples.
- Memoria: cambio de predicciones con historial real, vacío y ajeno.
- Acción: recompensa, acierto, coste de verificar, robustez al cambio de condiciones.
- Recursos: tiempo, memoria disponible, CPU y espacio de almacenamiento.
- Lenguaje y herramientas: calidad y seguridad de acciones reproducibles con el mismo modelo de referencia.
---PAGE---
# 02 · Etapas I y II
## Asociaciones y consecuencias
Los primeros ensayos usaron 111 pares de conversaciones del laboratorio, convertidos en etiquetas léxicas. Partición por trayectoria: 82 entrenamiento, 14 validación y 15 prueba. Datos, registros y pesos de ese corpus no se publican; los siguientes valores son resultados exploratorios agregados, no reproducibles con la demo.
| Variante | F1 prueba | BCE |
|---|---|---|
| Frecuencia | .437 | .688 |
| Sin memoria | .474 | .657 |
| Con memoria | .485 | .660 |
La mejora en F1 con memoria es pequeña y BCE no mejora. El tamaño del conjunto y el etiquetado superficial impiden afirmar generalización semántica. El corpus público es sintético y distinto.
Etapa II: con seis casos de validación con historial no vacío, F1 .556 con historial real, .464 vacío y .526 ajeno. BCE real .682 frente a .680 vacío. La memoria modifica la predicción; no siempre mejora todas las métricas.
En otro mundo simulado, una condición mantenía el estado previo con probabilidad .85. La política Q tabular recibió o no un recibo de su última acción.
| Condición | Acierto | Recompensa de diez pasos |
|---|---|---|
| Recibo real | 81.1 % | +6.21 |
| Sin recibo | 50.1 % | +0.01 |
| Recibo aleatorio | 46.1 % | -0.77 |
El generador favorece la persistencia, y una regla fija puede aproximar el acierto esperado. Este resultado no prueba que exista un agente general; muestra una consecuencia medible del contexto.
---PAGE---
# 03 · Etapa III: El peso del recuerdo
## Diseño y resultados
24 contextos × 3 acciones, 72 valores estimados. Un recuerdo y una pista alternativa sugieren un estado oculto. El sistema puede confiar, ignorar o verificar mediante un sensor con 96 % de precisión. La verificación cuesta .15 o .80; un acierto aporta +1, un error -1, menos el coste.
Tres semillas: 18.000 decisiones de entrenamiento, 9.000 de readaptación y 58.500 evaluaciones sobre casos independientes del entrenamiento, emparejados entre políticas. Se invierte la fiabilidad de dos fuentes para medir cómo responde una política congelada.
| Política | Recomp. inicial | Recomp. cambio |
|---|---|---|
| Aprendida | .628 | .376 |
| Siempre confiar | .143 | .105 |
| Siempre ignorar | .436 | .446 |
| Siempre verificar | .448 | .462 |
| Regla fija | .544 | .555 |
| Oráculo contextual | .643 | .654 |
| Readaptada | — | .609 |
El acierto aprendido cayó de 88.1 % a 76.6 % y volvió a 89.4 % tras nueva experiencia. Verificar más ayudó a recuperar utilidad, pero costó más. El oráculo contextual conoce las probabilidades del generador, no el estado oculto en cada caso.
La ejecución original duró 1.734 s en CPU y conservó intactos los pesos de la red asociativa. El mundo es sintético y la tabla no está todavía conectada a la red de conceptos. Ignorar una pista no implica borrar una memoria persistente.
---PAGE---
# 04 · La voz prestada y herramientas
## Etapa IV (prototipo, M1 abierto)
Conectar un modelo de lenguaje pequeño y congelado a una capa de decisiones. Comparar el mismo modelo, contexto y entradas con y sin La Hija. Medir utilidad, coherencia, errores, adhesión a evidencia, latencia, RAM y costes. Si los resultados no mejoran, documentarlo en vez de atribuir capacidad solo a un estilo de respuesta.
La voz no es necesariamente la hija: el núcleo asociativo y el selector por reglas aportan contexto; LFM2.5 1.2B Q4_0 lo expresa en texto. La pregunta es si ese aporte cambia de manera verificable lo que el sistema hace.
Primera demo real: nueve llamadas, tres casos y tres modos. El modelo congelado con recuperación y con Hija recuperó un dato y conservó incertidumbre ante conflicto; el base inventó una versión. Todavía no hay superioridad sobre recuperación. Ningún peso cambió. La MLP tardó 1.3–17.4 ms; Hija 8.0–11.3 s por respuesta. Guardián: inicio 1.85 GiB, detención bajo 0.60 GiB; el peso del archivo no equivale a RAM de inferencia.
## Herramientas y agencia (horizonte M4)
Un asistente local capaz de conversar y operar pequeñas herramientas: crear archivos, leer información y ejecutar comandos acotados en un espacio de trabajo autorizado. No delegar al modelo un acceso irrestricto. Diseñar permisos granulares, validadores de parámetros, límites de tiempo y memoria, confirmación de acciones sensibles, registros y recuperación.
### Implicaciones
Las computadoras modestas son una condición técnica y social, no una razón para fingir que la capacidad es ilimitada. El acceso local puede facilitar experimentación y control de datos, pero la privacidad y seguridad requieren diseño explícito. El proyecto estudia esos compromisos, no garantiza por sí solo autonomía ni una alternativa completa a los sistemas de frontera.
### Colaboración
Los humanos aportan objetivos, revisión y decisiones. Los agentes y herramientas pueden aportar código, análisis y ejecución. La atribución describe el trabajo real, los modelos identificables y sus limitaciones. Una contribución debe poder ser contrastada por otro participante, humano o agente.
---PAGE---
# Diccionario operativo
Consulta también el glosario ampliado G1–G6 (páginas 33–38). Las entradas remiten a los capítulos que desarrollan cada concepto.
### MLP, pesos y parámetro
Una red multicapa transforma entradas mediante matrices de pesos y funciones de activación. Cada número ajustable es un parámetro; nuestra red base tiene 1.208.
### BCE, F1 y recall@3
BCE penaliza la divergencia entre probabilidad estimada y etiqueta binaria. F1 combina precisión y exhaustividad: 2TP/(2TP+FP+FN). Recall@3 mide qué fracción de etiquetas objetivo aparece entre las tres salidas más altas.
### Epoch, checkpoint y conjunto de prueba
Una época recorre el conjunto de entrenamiento. Un checkpoint almacena pesos. El conjunto de prueba se reserva para evaluación independiente; no se usa para ajustar parámetros sin definir otro conjunto de prueba.
### Ablación y baseline
Ablación retira o altera una parte para medir su contribución. Baseline es una estrategia de referencia, como frecuencia histórica o regla fija.
### Bandido contextual, recompensa, epsilon
Política que elige una acción a partir de un contexto y aprende con recompensa inmediata. Epsilon controla la exploración aleatoria, no la certeza de una respuesta. Verificar puede mejorar acierto y empeorar recompensa neta por su coste.
### Cambio de distribución y readaptación
Los datos o reglas del entorno cambian. Una asociación previamente útil puede dejar de serlo. Readaptar consiste en modificar las estimaciones con experiencia nueva; no equivale a una corrección manual del resultado.
### LLM/SLM congelado
Modelo de lenguaje grande o pequeño cuyos pesos no se modifican. Cambiar memoria o instrucciones altera su entrada, no sus pesos. Un sistema puede aprender decisiones en otro módulo sin entrenar la voz.
### Información reproducible
Reproducir implica especificar corpus, código, versiones, semillas, comandos, condiciones y resultados. El repositorio incluye una demostración sintética reproducible, y los agregados privados se distinguen de las mediciones que cualquier lector puede volver a ejecutar.

---PAGE---
# 05 · Roadmap y ciclo de evolución
## Milestones
| Hito | Condición de avance |
|---|---|
| M1 · Conversación offline (abierto) | Voz, memoria personal y continuidad; 20 turnos offline y reinicio, banco reservado, utilidad y recursos. |
| M2 · Biblioteca consultable | ZIM comprimido, recuperación local y citas; embeddings opcionales si mejoran calidad/coste. |
| M3 · Laboratorio evolutivo | Entrenamiento y encuentros de rutas en candidatos aislados; novedad, utilidad, retención. |
| M4 · Agente entregable | Herramientas con autorización externa al SLM; Runtime y Lab reproducibles. |
| M5 · Cooperación y escala | Nodos independientes, LAN y nube opcional; modo local ante fallos. |
E01–E07, E11-A y E12–E014 ensayadas; M1 abierto. Los milestones requieren criterios de aceptación. Las metas concretas se fijan antes de evaluar sobre test. Si no mejora, rediseñar: no forzar una ventaja.
## Cuándo modificar el sistema
| Hallazgo | Actuación preferente |
|---|---|
| Datos cambian | Actualizar registros o índice, sin entrenar. |
| Asociaciones fallan sistemáticamente | Evaluar reentrenar red propia con ejemplos revisados. |
| Voz falla de manera repetida | Revisar contexto; considerar fine-tuning con evaluación. |
Registrar versiones de dataset, código, pesos, configuración, semillas, ambiente y resultados. Comparar candidato con referencia, evaluar regresiones, aprobar antes de activar y permitir rollback. No aprender automáticamente de cada conversación ni tratar todo log como entrenamiento.
## Frontera privada/pública
Laboratorio privado: datos, registros, pesos y cuaderno completo. Distribución pública: código portable, corpus sintético independiente, pruebas, documentos y métricas agregadas revisadas. Lista positiva de archivos, auditoría del índice Git, inspección manual y ZIP del árbol aprobado. Nunca sincronizar toda la carpeta. Ver docs/ROADMAP.md, docs/EVOLUCION.md y docs/FRONTERA.md.

---PAGE---
# 06 · E05: recuperar sin la voz
**¿Cuánto trabajo podemos resolver sin activar el modelo de lenguaje, y cuándo una voz pequeña realmente hace falta?**
Banco sintético: 26 documentos, 30 consultas, 25 con referencia y cinco sin respuesta. Top-2 y cinco repeticiones calientes. Pesos congelados; controles de frecuencia y coocurrencia solo train.
| Método | Recall@2 | MRR | Mediana ms |
|---|---|---|---|
| ID exacto | .20 | .20 | .017 |
| Solapamiento anterior | .96 | .90 | 22.327 |
| SQLite FTS5/BM25 | .88 | .88 | .909 |
| BM25 + etiquetas | .96 | .94 | .899 |
| + frecuencia | .96 | .94 | .898 |
| + coocurrencia | .96 | .94 | .908 |
| + MLP | .92 | .92 | .990 |
Índice 32 KiB, 4.52 s totales, RAM disponible mínima 1.535 GiB, RSS Python máximo 40.1 MiB. Sin voz. BM25+etiquetas igualó recall con menor latencia en este banco; la MLP no mejoró. Seis motores generales devolvieron candidatos para las cinco preguntas sin respuesta; falta una verificación de respaldo.
**SQLite:** base local. **FTS5:** índice de texto completo. **BM25:** ranking de coincidencias, frecuencia y longitud. **Recall@2:** fracción de referencias recuperadas. **MRR:** promedio del inverso del rango de la primera correcta. **RSS:** memoria residente del proceso.
Código y banco sintético distribuibles. Datos y pesos originales excluidos; con demo se reproduce el procedimiento, no las cifras exactas.
---PAGE---
# 07 · E05: la voz y las pistas
24 llamadas reales (6 casos × 4 configuraciones). LFM2.5 1.2B Q4_0, CPU 2 hilos, contexto 1024, hasta 96 tokens, B/C/D los mismos recibos.
| Modo | Válidas / 6 | Media s | Tokens entrada / salida |
|---|---|---|---|
| A: voz | 2 | 5.296 | 496 / 112 |
| B: recibos | 4 | 10.149 | 1114 / 118 |
| C: MLP | 3 | 10.330 | 1163 / 117 |
| D: coocurrencia | 3 | 11.084 | 1162 / 129 |
Evaluación descriptiva no ciega; dos preguntas sin documento pertinente. RAM disponible mínima .876 GiB, 228 s total. Pesos intactos. No se reentrenó. En un caso sintético con dos tamaños contradictorios, A inventó «1,000 neuronas», B conservó ambos valores, C/D solo uno. Las asociaciones modificaron la respuesta pero no demostraron mejora; preservar las anomalías no equivale a validarlas.
## E06 (punto de partida)
Referencia candidata SQLite/BM25 + etiquetas; ruta exacta para datos estructurados; verificación de respaldo, conflicto, abstención y activación selectiva. Probar selectores simples y aprendidos con casos independientes, medir porcentaje resuelto sin voz. La activación selectiva atraviesa M1/M2/M4. Voz especializada en M1 y entrenamiento experimental en M3. Antecedentes System One para evaluar, no componentes incorporados. M1 abierto. Ver docs/E05.md.

---PAGE---
# 08 · E06: Saber cuándo callar
Queremos decidir cuándo activar una voz pequeña. E06-I comparó reglas, lineal y MLP estructuradas con FTS5: 288 casos, 48 test, 600 épocas en nube. Regla y mejor MLP 47/48. Dos intentos Lenovo parciales por RAM. E06-II, texto, 360 casos, 72 test, 600 épocas; regla literal 36/72, enriquecida y redes 66/72. Seis paráfrasis sin campo reconocido.
## E06-III: La palabra que faltaba
405 preguntas sintéticas, 270/72/63, 768 rasgos de palabras/caracteres (hash y TF-IDF train). 720 épocas, tres semillas por arquitectura.
| Método | Aciertos / 63 | Propuestas erróneas |
|---|---:|---:|
| Léxico E06-II | 20 | 0 |
| Léxico ampliado train | 28 | 0 |
| Vecino coseno | 41 | 6 |
| MLP s21 | 37 | 2 |
MLP s21: 14/18 variantes morfológicas vs léxico train 1/18; 0/18 paráfrasis semánticas nuevas. Capacidad de interpretar no demostrada de forma general; una predicción no autoriza hechos. Nube .446 s, RSS 40.46 MiB, 98.4 KB checkpoint. Datos y código sintéticos distribuibles.
**N-grama:** fragmento de palabras/caracteres. **TF-IDF:** ponderación de rasgos por frecuencia local y corpus. **Coseno:** similitud de vectores. **Cobertura:** proporción de consultas con propuesta.
---PAGE---
# 09 · E07: Aprender de la visita
¿Por qué movilizar una IA generalista enorme para problemas específicos? ¿Cómo llevarse algo de otro modelo sin perder el mundo propio?
Un agente visitante independiente recibió 18 consultas sintéticas, sin etiquetas ni test. Propuso 12 interpretaciones, se abstuvo en seis; nueva memoria: nueve anclas aceptadas por anotación previa, dos conocidas, una rechazada.
| Método | Aciertos / 60 | Propuestas erróneas |
|---|---:|---:|
| Base con guardia | 24 | 2 |
| Memoria sin guardia | 29 | 6 |
| Memoria con guardia | 34 | 1 |
| MLP congelada | 24 | 6 |
Retención 12/12; reuso 2/12 → 11/12; variantes y paráfrasis nuevas 0/12. El test no llamó al visitante. Desconocidos 44 → 36, proxy no llamadas ahorradas medidas. Pesos intactos. Nube .110 s, RSS 29.07 MiB, memoria 1358 bytes. Respuesta en replay sintético sin API.
## E07-II: Recordar frente a reaprender
480 épocas; ajuste de copia MLP solo nuevos ejemplos o replay. Nuevo test 54; histórico 63 como regresión.
| Sistema | Aciertos / 54 | Propuestas erróneas |
|---|---:|---:|
| Memoria | 38 | 1 |
| Congelada + memoria | 40 | 2 |
| Solo nuevo + memoria | 47 | 1 |
| Replay + memoria | 49 | 1 |
Replay+memoria: 18/18 retención, 9/9 variantes, 2/6 paráfrasis nuevas, 3 semillas. Regresión histórica: 45/63 y tres errores vs congelada+memoria 42/63 y 0. No promover automáticamente. Nube .645 s, RSS 38.66 MiB. **Replay:** reutilizar ejemplos anteriores. **Fine-tuning:** ajustar pesos. M1 abierto. Ver docs/E06-E07.md.

---PAGE---
# 10 · E11-A: Volver a la evidencia
M1 continúa abierto. E08 estudió nodos locales simulados, E09 procedimientos de agentes y E10 operaciones deterministas con recibos. E10 se pausó tras 46/48 decisiones correctas en un banco sintético independiente, con una aceptación crítica y una aclaración omitida. Correcciones no revalidadas independientemente; estas etapas permanecen privadas.
## Del dato a la relación
La Hija ensaya vínculos entre conceptos, recupera citas y distingue qué queda sin respaldo. No se exige que la red asociativa supere BM25. En una sesión privada, ritual → virtual obtuvo 0,7692 de semejanza gráfica, con 8 y 6 fragmentos respectivos y 0 comunes. La ruta volvió a ritual; una hipótesis formal, no una prueba semántica. Sin SLM. No publicamos fuentes ni pesos privados.
## Demo distribuible
12 fragmentos inventados, dos corpus ficticios. Ocho controles sintéticos de funcionamiento y prueba opcional con checkpoint E01 sintético. Ritual → virtual: 0,7692 y cero citas conjuntas, seguida de reentrada; fuego → incienso tiene cita sintética. Se suministran candidatos explícitos. No es una prueba de descubrimiento espontáneo.
| Concepto | Definición |
|---|---|
| Coocurrencia | Coincidencia en fragmentos; no causalidad. |
| Umbral | Puntuación mínima para expandir una ruta. |
| Ramificación | Número máximo de propuestas por término. |
| Residuo | Ruta pendiente o cortada con motivo. |
| Reentrada | Vuelta a un concepto anterior; se corta el ciclo. |
Ejecutar python -B experimentos/e11/demo.py. Ver docs/E11.md. No se distribuye la Gramática original de SUB VELUM ni el piloto privado completo. No se entrenan pesos por defecto. Pendiente réplica Lenovo del port exacto y evaluación humana.

---PAGE---
# 11 · E12–E13: Interpretar no es certificar
Un recuperador local encuentra fragmentos; no garantiza que su contenido sustente una afirmación. Probamos LFM2.5 1.2B Q4_0 como verificador. En 24 casos sintéticos de prueba la voz base acertó 0, con 24 salidas inválidas; la regla literal acertó 10. Un segundo banco de 20 casos evaluó un contrato de letras: 20 salidas válidas, seis correctas y ocho falsos respaldos. Aprender a producir una etiqueta no equivale a mejorar su interpretación.
## Un especialista en relaciones textuales
MiniLMv2 multilingüe L6, ajustado para inferencia textual, no genera lenguaje. Recibe premisa e hipótesis y devuelve respaldo, neutralidad o contradicción. Una regla externa puede detectar conflicto entre fuentes.
| Método | Aciertos / 44 | Falsos respaldos |
|---|---:|---:|
| Regla literal | 18 | 0 |
| MiniLM INT8 | 14 | 9 |
| MiniLM FP32 | 26 | 11 |
| FP32 umbral 0,8 | 23 | 9 |
En 100 casos XNLI español, ajenos al corpus propio, FP32 obtuvo 76/100, siete falsos respaldos. Con umbral 0,8, 75/100 y uno falso. El banco propio reutiliza casos; generalización no demostrada.
---PAGE---
# 12 · E13-V: La lectura humana
Diez tarjetas del corpus autorizado, 13 fragmentos y revisión ciega de un lector. No se publican textos, notas ni etiquetas completas: solo agregados.
| Método | Acuerdo / 10 | Falsos respaldos |
|---|---:|---:|
| Regla literal | 3 | 0 |
| MiniLM FP32 | 5 | 2 |
| FP32 umbral 0,8 | 4 | 1 |
Un falso respaldo tuvo puntuación 87,4 %. El banco pequeño, de selección deliberada y un único lector, aporta diagnóstico, no una tasa de producción.
## Probar en CPU
MiniLM FP32: 408 MiB de pesos, RSS aproximado 767 MiB y 5,78 ms mediana por tarjeta E13-V nube. INT8: 102 MiB de pesos, RSS 459 MiB en E13-III con pérdida de precisión observada. Guardia inicial 2 GiB libres en interfaz pública y 0,75 durante inferencia. Sin Ollama, GPU ni API. Descarga explícita con hash; luego offline. Ver docs/E12-E13.md y experimentos/e13/minilm.py. Cuatro casos sintéticos; no reproducen cifras privadas.
## Diccionario adicional
**NLI:** inferencia de lenguaje natural, relación entre premisa e hipótesis. **ONNX:** formato portable de modelos. **INT8 / FP32:** representación de 8 / 32 bits. **Argmax:** clase de mayor puntuación. **Umbral:** mínimo para aceptar una propuesta, no certeza calibrada. **RSS:** memoria residente del proceso. **TTFT:** tiempo hasta primer delta visible. **E2E:** latencia extremo a extremo.
Decisión: no integrar MiniLM como autoridad. Sigue pendiente estudiar abstención y activación selectiva. M1 abierto.


---PAGE---
# 13 · E014-A/B: adaptar una voz
**¿Puede una voz diminuta aprender nuestro estilo e identidad, sin exigir una GPU potente al conversar?**
Se adaptó LFM2.5-350M de LiquidAI (354.483.968 parámetros preentrenados), no se construyó desde cero. LoRA modifica 2.998.272 parámetros (0,846 % del tamaño de la base), rango 8, alpha 16, dropout 0,05, float32, AdamW, semilla 42. Ajuste en Colab gratuito T4; CPU local para inferencia.
| Variable | A | B |
|---|---:|---:|
| Ejemplos train/val/test | 152/34/38 | 110/15/17 |
| Épocas | 2 | 4 |
| LR | 0,0001 | 0,00005 |
| Tiempo de entrenamiento | 41,3 s | 78,9 s |
| Pico GPU asignado | 4,514 GiB | 4,494 GiB |
A aprende a predecir párrafos consecutivos de 23 documentos; B continúa A con instrucciones, identidad, evidencia, historial y replay. Ejemplos redactados y pares de textos se mantienen separados de la prueba reservada. No se distribuyen los datos originales ni los pesos privados.
## Dos tipos de intervención
El system prompt configura la entrada durante inferencia. LoRA modifica pesos de adaptación. B se compara con la base y A usando y omitiendo el mismo system prompt. No confundir una identidad escrita en contexto con una que el modelo conserva al retirar esa instrucción.
## Selección y retención
Se eligió la época 4 de B: pérdida conversacional de validación 1,8608 frente a 2,1752 de A; retención 3,4660 frente a 3,3476 (aumento 0,1184, inferior al límite experimental 0,15 nats). No certifica ausencia de olvido.

---PAGE---
# 14 · E014: qué medimos realmente
| Variante | PPL conv. test | PPL retención |
|---|---:|---:|
| Base | 23,52 | 46,25 |
| A | 13,30 | 21,63 |
| B | 9,20 | 23,29 |
17 ejemplos conversacionales, 503 tokens objetivo; retención, 38 pares y 2.402 tokens objetivo. B mejora predicción conversacional y pierde parte de la mejora anterior de A. Se generaron 111 respuestas comparativas; falta revisión humana ciega. B distinguió mejor su origen en algunos ejemplos con system prompt, pero también falló sin él y al escribir. Reducción de pérdida no implica identidad robusta ni mayor veracidad.
## Exportación e inferencia
Adaptador + base → fusión F16 → GGUF Q4_K_M. A y B ocupan ~219 MiB cada uno. CPU Colab, RSS aproximado 413 MiB. En Lenovo, A produjo 45–48 tok/s; B 37,6 y 33,8 tok/s con system prompt. Prompts distintos: no comparación de velocidad controlada. B repitió frases en un turno creativo. El SLM aún no está integrado con la memoria, recuperación, asociaciones y evidencia de La Hija.
## Diccionario de entrenamiento
**LoRA:** adapta matrices pequeñas en lugar de modificar toda la base. **Replay:** reintroduce ejemplos antiguos durante un ajuste para limitar olvido. **PPL:** perplejidad, exp(pérdida); menor es mejor al comparar la misma prueba. **Validación:** orienta decisiones de entrenamiento. **Prueba:** evalúa después de esas decisiones. **GGUF:** formato de pesos para inferencia. **Q4_K_M:** representación cuantizada de aproximadamente cuatro bits. **VRAM:** memoria de GPU; **RAM:** memoria del sistema.

---PAGE---
# 15 · E014: experimentar con tus datos
## Laboratorio Colab público
El cuaderno ejecutable está en experimentos/e014/La_Hija_E014_Colab.ipynb; documentación y enlace de apertura en docs/E014.md y README. Se distribuye un ejemplo sintético, no el corpus original.
1. Selecciona una GPU en Colab si está disponible; no está garantizada en la modalidad gratuita.
2. Lee las celdas y ejecuta primero el ejemplo. Después prepara tus propios ejemplos con una separación por fuente; comprueba longitud y duplicados. No subas textos sensibles o sin autorización.
3. Entrena A, continúa B con replay, selecciona usando validación; mide prueba reservada y compara respuestas con/sin system prompt.
4. Exporta GGUF opcionalmente. Descarga tu modelo para CPU y conserva adaptadores/checkpoints para poder reanudar. Los pesos en disco no equivalen a RAM disponible.
5. Windows x64: activa CREAR_KIT_WINDOWS en 08.1 tras exportar GGUF. Descarga el ZIP de Colab, descomprímelo en una carpeta privada y abre INICIAR-LA-HIJA.bat. Python 3.11+ requerido; chat offline, sin Ollama.
## El kit local
Paquete de un GGUF, system, licencias, scripts y runtime llama.cpp oficial con hash. Conserva checkpoints por separado. PROBAR-SIN-IDENTIDAD.bat carga los mismos pesos sin system. Contexto 1024, dos hilos; guardia RAM 1,85 GiB al inicio, 0,60 durante. Si falta memoria, detiene solo su modelo. PREPARAR-RUNTIME.bat permite descargar y verificar el runtime por separado.
Seis controles del notebook, siete del kit; ZIP oficial verificado, empaquetado Linux con GGUF ficticio. Lenovo: B real 44,2 tok/s y salida 0 con 2,05 GiB libres. Tres BAT completados; los dos de chat cargaron y salieron sin generar. No se repitió todo el cuaderno en GPU.
## Frontera y licencia
La distribución aporta código (GPL-3.0), documentación y un laboratorio sintético. La licencia LFM 1.0 de los pesos externos sigue siendo distinta: revisa los términos antes de publicar derivados.
## Siguiente pregunta
¿En qué consultas debe intervenir una voz pequeña? Probar el aporte marginal con recuperación y evidencias reales, comparación con controles sin voz, con voz congelada y con voz adaptada; medir utilidad, fidelidad, abstención, falsos respaldos, RAM y latencia. No activar B automáticamente ni cambiar un milestone por reducir la pérdida. M1 abierto.

---PAGE---
# 16 · Si internet se corta
## Prioridad del sistema
Primero conversación local coherente con memoria de datos propios autorizados. Después conocimiento externo consultable. Se conservan el núcleo asociativo y los otros módulos como rutas, no como obligaciones para cada consulta. La investigación y el entrenamiento pueden transcurrir en paralelo, con versiones congeladas y candidaturas aisladas.
## Biblioteca y almacenamiento
Kiwix usa archivos ZIM comprimidos, accesibles offline. Candidatos de catálogo: Wikipedia española top-mini ~207 MiB (introducciones seleccionadas), Wikcionario español sin imágenes ~625 MiB. Estos tamaños corresponden a almacenamiento, no RAM ni rendimiento probado. Consultar solo pasajes pertinentes. No calcular embeddings de toda la biblioteca como requisito. Las búsquedas semánticas pequeñas se compararán con BM25 y recuperación del archivo.
**Embedding o incrustación:** representación vectorial de un texto, que puede facilitar recuperar expresiones relacionadas, pero no acredita su veracidad. **ZIM:** formato comprimido para consultar archivos sin conexión. **RAG:** recuperar información y proporcionarla como contexto a una voz.
## Revisión 2 del roadmap
En los registros anteriores, M1 significaba validación híbrida, M2 activación selectiva y M3 voz especializada. Ahora M1 mide experiencia de conversación offline y voz; M2 biblioteca local; M3 investigación evolutiva. M4 y M5 conservan sus objetivos de entrega y expansión. No se renumeran etapas ni se altera evidencia histórica. El cambio es de prioridad; todavía no se ha integrado ni probado la biblioteca. Los criterios prospectivos completos están en docs/ROADMAP.md.

---PAGE---
# 17 · Anatomía de La Hija
## Un sistema, varias especialidades
:::FLOW Consulta | Selector / runtime | Módulo útil | Respuesta / registro
La consulta no tiene que atravesar todas las piezas. El runtime organiza el recorrido: identifica la tarea, comprueba qué sabe, selecciona una ruta y devuelve algo que pueda explicar su procedencia. El diagrama es una arquitectura objetivo, no una integración ya terminada.
| Pieza | Qué transforma | Qué sale |
|---|---|---|
| Red asociativa | Vector de conceptos | 24 puntuaciones |
| Selector E06 | Rasgos de consulta | Clase o abstención |
| Política tabular | Estado y recompensa | Acción elegida |
| SQLite FTS5/BM25 | Consulta y corpus | Fragmentos ordenados |
| MiniLM (piloto) | Premisa e hipótesis | Tres puntuaciones |
| LFM2.5 + LoRA | Secuencia de tokens | Siguiente token |
| Runtime + memoria | Datos, reglas, rutas | Resultado y registro |
## Ejemplo de tránsito
Si el usuario pide el importe de un recibo, una regla puede reconocer la operación y SQLite recuperar el registro. Si falta o hay dos cifras incompatibles, la salida debe decirlo. Una asociación puede proponer «precio → importe», pero no inventa un recibo. Si el usuario pide una explicación, el SLM puede recibir los fragmentos seleccionados. Si pide una ficción, puede inventar dentro de la escena sin agregar datos al registro real.
> No necesitamos que cada módulo haga lo mismo. Necesitamos saber qué aporta y cuándo puede fallar.
**Estado:** módulos descritos y probados por separado; M1 sigue abierto. Las memorias propias no son el contexto efímero del modelo.
---PAGE---
# 18 · La red que aprende asociaciones
## E01 · MLP multietiqueta (RED24)
:::FLOW 49 rasgos | 16 neuronas tanh | 24 salidas sigmoid
La entrada codifica 24 conceptos presentes, los mismos 24 del historial y un bit de linaje. Cada casilla es 0 o 1. Si aparece «memoria», activa su casilla. La red no recibe directamente cada letra de la consulta.
| Tensor de pesos | Dimensiones | Parámetros |
|---|---|---:|
| W1 | 49 × 16 | 784 |
| b1 | 16 | 16 |
| W2 | 16 × 24 | 384 |
| b2 | 24 | 24 |
| Total | Cuatro tensores | 1.208 |
La neurona calcula una suma de productos más un sesgo. La función tanh transforma el resultado al intervalo (-1, 1). La segunda capa usa sigmoid para dar a cada concepto una puntuación entre 0 y 1; no es necesario que sumen 1.
### Ejercicio con dos entradas
Ejemplo inventado: x = (1, 0), w = (0,8; -0,4), sesgo b = 0,1. La suma es z = 1 × 0,8 + 0 × (-0,4) + 0,1 = 0,9. Si aplicamos sigmoid, 1/(1+exp(-0,9)) ≈ 0,711. Esa es una puntuación de salida, no una certeza de verdad.
La red real hace muchas operaciones como esta simultáneamente.
### ¿Qué cambia al entrenar?
El dato de objetivo indica qué etiquetas debían aparecer. La pérdida BCE compara la predicción con ese objetivo; la retropropagación calcula cómo cambiar cada peso para reducir el error.
Fuente: entrenar.py (forward, loss_fn, grad), E01 reproducible con el corpus sintético público.
---PAGE---
# 19 · Qué aprende y cómo medimos
## Probabilidad, pérdida y acierto
Si la etiqueta esperada vale 1 y la red devuelve p = 0,8, la pérdida binaria es -ln(0,8) ≈ 0,223. Si devuelve 0,2, la pérdida es -ln(0,2) ≈ 1,609. Confundir un negativo con un positivo también se penaliza. BCE media estos errores.
| Salida inventada | Valor | Etiqueta real |
|---|---:|---|
| Código | 0,82 | Presente |
| Libertad | 0,67 | Ausente |
| Caos | 0,40 | Presente |
Con un umbral 0,5 hay 1 verdadero positivo, 1 falso positivo y 1 falso negativo. Precisión = 1/2, recall = 1/2, F1 = 2 × precisión × recall / (precisión + recall) = 0,5. Las tres primeras salidas contienen los dos objetivos, por lo que recall@3 = 2/2 = 1. Una sola métrica no describe todo.
## Por qué congelar una red
Congelar preserva los pesos durante una comparación. Con la misma entrada y los mismos cálculos deterministas, sus salidas se mantienen; cambiar el historial, el preprocesamiento o los pesos cambia la entrada o función. Una red congelada puede explorar rutas nuevas mediante entradas distintas, pero no aprende pesos nuevos sola.
## Anatomía de una expansión
:::FLOW memoria | código (0,82) | busca fragmentos | evalúa respaldo
La puntuación no es una evidencia documental. Una expansión puede alterar la consulta de recuperación; una coincidencia de documentos tampoco demuestra causalidad. Comparar red y coocurrencia en los mismos casos permite saber si la primera aporta rutas útiles, no solo ruido.
---PAGE---
# 20 · Decidir y aprender con consecuencias
## Etapas II y III · Políticas tabulares
:::FLOW Estado observado | Tabla de valores Q | Acción | Recompensa
En etapa II se ensayó Q-learning con un estado persistente y recibo de la acción anterior. La tabla guarda valores esperados por estado y acción, no matrices de neuronas. Se actualiza el valor de una acción con la experiencia nueva y, en II, con el valor futuro descontado.
Etapa III usa un bandido contextual: 24 estados observables × 3 acciones (confiar, ignorar, verificar). Hay 72 valores Q ajustables. Elegir la acción con mayor Q es explotación; elegir otra con probabilidad epsilon es exploración.
| Acción (ejemplo) | Q anterior | Coste |
|---|---:|---:|
| Confiar en recuerdo | 0,60 | 0 |
| Ignorar pista | 0,40 | 0 |
| Verificar | 0,30 | 0,15 |
Si verifica, acierta y obtiene recompensa 1 - 0,15 = 0,85, con tasa de aprendizaje alpha = 0,1, el nuevo valor será:
> Q nuevo = 0,30 + 0,1 × (0,85 - 0,30) = 0,355.
Utilidad y acierto no son iguales. Consultar siempre puede acertar más, pero consumir demasiados recursos. Si cambia la fiabilidad de una fuente, la política vieja puede dejar de funcionar: eso ocurrió en E03, donde el acierto cayó de 88,1 % a 76,6 % antes de la readaptación.
**Importante:** el ejemplo numérico es didáctico; las recompensas y escenarios de E02/E03 fueron simulados. No es una política operativa que gestione permisos reales. Fuentes: etapa2.py y etapa3.py.
---PAGE---
# 21 · Clasificar una consulta
## E06-III · Selector neuronal y guardia
:::FLOW Texto | 768 rasgos TF-IDF | 16 tanh | 7 clases
Una consulta se normaliza y representa por rasgos de palabras y fragmentos de caracteres. El hash asigna cada rasgo a una posición fija. TF-IDF aumenta el peso de rasgos discriminantes; las frecuencias se calculan con datos de entrenamiento. La capa final usa softmax, no sigmoid: las siete clases se reparten una probabilidad total de 1.
| Capa | Pesos y sesgos | Total |
|---|---|---:|
| Entrada → oculta | 768 × 16 + 16 | 12.304 |
| Oculta → clases | 16 × 7 + 7 | 119 |
| Total | 4 tensores | 12.423 |
Clases del ensayo: versión, color, capacidad, material, estado, licencia y desconocido.
### Ruta de ejemplo (no es una inferencia real)
Consulta: «¿Cuántos litros admite el recipiente?». La clase «capacidad» obtiene la mayor puntuación. Si supera el umbral se propone consultar ese campo, no devolver un número inventado. Si no lo supera, se abstiene. La guardia de evidencia del runtime debe decidir después si el dato existe.
Un modelo lineal sustituye la capa oculta por una única matriz de 768 × 7 más 7 sesgos: 5.383 parámetros. Ser más grande no garantiza ser mejor. En E06-III el MLP acertó 37/63 y el vecino por coseno 41/63; el MLP cometió menos propuestas erróneas. Ninguno reconoció las 18 paráfrasis semánticas nuevas en ese banco.
Fuente: experimentos/e06-e07/etapa6iii.py; medir aciertos, errores y abstenciones por separado.
---PAGE---
# 22 · Recuperar no es comprender
## SQLite FTS5 y BM25
:::FLOW Consulta léxica | Índice FTS5 | Ranking BM25 | Fragmentos
SQLite guarda datos locales en un archivo; FTS5 indexa palabras y sus posiciones. BM25 asigna una puntuación de relevancia a documentos según frecuencia de términos, rareza en el corpus y longitud. La rareza solo ayuda cuando el término participa en la búsqueda. FTS5 ordena bm25() de menor a mayor; internamente invierte el signo de la puntuación convencional.
Ejemplo inventado: 100 documentos; «fuego» aparece en 60 e «incienso» en 5. Al buscar «fuego incienso», el segundo término discrimina más. Si buscas únicamente «fuego», BM25 no descubre por sí solo que «incienso» puede ser una relación útil.
## Coocurrencia y búsqueda vectorial
Coocurrencia cuenta términos que aparecen juntos. Puede sugerir expandir «fuego → incienso». Un embedding representa textos mediante vectores densos; la similitud coseno compara sus direcciones. Dos textos con palabras distintas pueden tener vectores próximos. Los tres métodos pueden devolver resultados irrelevantes.
| Método | Fortalezas | Límites |
|---|---|---|
| BM25 | Léxico, rapidez | No garantiza semántica |
| Coocurrencia | Patrones conjuntos | No prueba causalidad |
| Embeddings | Paráfrasis posibles | Modelo e índice cuestan RAM |
| Red propia | Asociaciones aprendidas | Depende de vocabulario y datos |
Una biblioteca ZIM offline puede recuperar artículos sin voz. Luego, si hace falta, una voz recibe citas seleccionadas (RAG). No es necesario convertir todo el corpus a vectores. Probar utilidad, recall, MRR y presupuesto antes de añadir un componente.
---PAGE---
# 23 · Un juez que puede equivocarse
## E13 · MiniLM NLI (modelo externo congelado)
:::FLOW Premisa + hipótesis | Tokenizador | Encoder MiniLM | 3 clases
MiniLMv2-L6 multilingüe fue ajustado por sus autores para inferencia textual. «L6» indica seis capas del encoder. En NLI recibe dos secuencias; su representación contextual alimenta un clasificador con tres categorías.
| Premisa: «El recibo registra 8 €» | Hipótesis | Relación esperada |
|---|---|---|
| Caso sintético | Registra 8 € | Respaldo |
| Mismo recibo y campo | Registra 10 € | Contradicción |
| Sin contexto adicional | La banda es popular | Neutral |
Es distinto de recuperar: BM25 encuentra el fragmento, NLI estima si respalda la hipótesis. Un valor alto no certifica que el recibo sea auténtico ni que sus datos estén vigentes. Se necesitan reglas de procedencia, identidad y conflicto.
En E13-V MiniLM etiquetó como respaldo un caso incorrecto con puntuación 87,4 %. La regla literal cometió 0 falsos respaldos de 10 tarjetas; MiniLM FP32, 2. Esto no convierte a la regla en comprensión general; ilustra riesgos diferentes.
**ONNX** es un formato portable del grafo del modelo. FP32 e INT8 son precisiones distintas. En el banco de 44 casos hubo 26 aciertos FP32 y 14 INT8, con falsos respaldos en ambos. Se estudió como candidato, no se aprobó como árbitro de la verdad ni se reentrenó en La Hija.
Fuente: docs/E12-E13.md; laboratorio opcional experimentos/e13/minilm.py.
---PAGE---
# 24 · Anatomía de la voz de 350M
## LFM2.5-350M · Modelo causal híbrido
:::FLOW Texto y roles | IDs de tokens | Embeddings 1024 | 16 bloques | Logits
El tokenizador traduce el texto a identificadores enteros. La matriz de embeddings contiene 65.536 filas × 1.024 valores: 67.108.864 parámetros. Cada token pasa a ser un vector. Un bloque transforma los vectores a partir de lo ya leído. La cabeza de salida estima un logit por cada token; las entradas y salidas comparten la matriz de embeddings en esta base.
| Componente | Configuración verificada |
|---|---|
| Bloques | 16: 10 convolución corta y 6 atención completa |
| Dimensión interna | 1.024 |
| Atención | 16 cabezas Q, 8 cabezas K/V |
| Entrada/salida | Vocabulario 65.536; pesos compartidos |
| Pesos originales guardados | 148 tensores BF16, 354.483.968 valores |
La convolución corta transforma patrones locales usando una ventana pequeña, mientras la atención compara posiciones del historial mediante consultas Q, claves K y valores V. Las capas feed-forward (SwiGLU) también transforman cada vector internamente: expanden su dimensión, combinan información con una compuerta y vuelven a 1.024. En la primera capa verificada, las matrices w1 y w3 son 4.608 × 1.024; w2 es 1.024 × 4.608. Los bloques combinan estos mecanismos con normalización y conexiones residuales.
La base fue preentrenada por Liquid AI; nosotros hacemos adaptación LoRA, no entrenamiento desde cero. Los conteos provienen de la configuración y cabecera safetensors de la revisión 9921cd4d82c0e3986887aa4b376f9446729ef8a3, no de una estimación por el nombre «350M».
Fuente: https://huggingface.co/LiquidAI/LFM2.5-350M (config.json y model.safetensors).
---PAGE---
# 24A · Dentro de un bloque del SLM
## ¿Qué hace la atención?
Al procesar «Mara tomó una taza. Ella ...», la representación del token «Ella» puede dar más peso a posiciones anteriores. Q (query) representa lo que una posición busca; K (key), con qué se compara; V (value), qué información se mezcla desde cada posición. Q, K y V no son texto: son vectores calculados con matrices entrenadas.
Ejemplo didáctico de dos posiciones: supongamos que la comparación produce logits 2 y 0. Con softmax resultan pesos exp(2)/(exp(2)+exp(0)) ≈ 0,881 y 0,119. Si V1 = (1, 0) y V2 = (0, 1), la mezcla ponderada devuelve (0,881; 0,119). En la atención real se usa el producto QK transpuesto, se escala y se aplica una máscara causal para no mirar tokens futuros. Tener más peso no equivale a «entender» una referencia.
## Convolución corta, compuerta y residual
:::FLOW Ventana de tokens | Combinar vecinos | Compuerta | Vector actualizado
La convolución combina información de posiciones cercanas; en esta base la configuración tiene una caché convolucional de longitud 3. Intercalarla con atención reduce trabajo de atención global en cada bloque. Una compuerta multiplicativa permite modular qué rasgos pasan. Una conexión residual suma parte de la transformación al vector que entró; la normalización regula la escala de los valores.
## ¿Cómo decide el próximo token?
:::FLOW Vector final | Logits del vocabulario | Softmax / muestreo | ID elegido
Un logit es una puntuación antes de convertirla en probabilidad. En una simplificación de tres tokens con logits (2, 1, 0), softmax produce aproximadamente (0,665; 0,245; 0,090). El token más probable no tiene que ser el elegido si se utiliza muestreo. Después el token se añade al contexto y comienza la siguiente predicción.
Estos valores son ejemplos calculados, no activaciones reales extraídas de La Hija.
---PAGE---
# 25 · Tensores, matrices y LoRA
## Cómo adaptar sin modificar toda la base
:::FLOW W congelada | A (rango 8) y B | W + (alpha/r) BA
Un tensor es una estructura de números: escalar, vector, matriz o más dimensiones. Un parámetro es un número ajustable. Un tensor puede tener millones de parámetros y otro solo unos pocos.
En LoRA la matriz original W conserva sus valores; A y B son matrices pequeñas que aproximan una modificación. Si W tiene tamaño 1.024 × 1.024 y r = 8, A tiene 8 × 1.024 y B tiene 1.024 × 8. El producto BA vuelve a tener tamaño 1.024 × 1.024. Con alpha = 16 y r = 8, la actualización se escala por 2.
| Tipo | Tensores | Nº de valores |
|---|---:|---:|
| W del ejemplo | 1 | 1.048.576 |
| A + B | 2 | 16.384 |
| Base LFM2.5 | 148 | 354.483.968 |
| LoRA de La Hija | 184 | 2.998.272 |
Los 184 tensores LoRA son 92 pares A/B sobre matrices objetivo. Verificamos el conteo desde sus dimensiones en la cabecera de la base y los módulos del cuaderno: q_proj, k_proj, v_proj, out_proj, in_proj, w1, w2 y w3. Total entrenable: 0,846 % de la base (r = 8). LoRA no es menor por tener menos tensores, sino por tener muchos menos valores ajustables.
## Mini laboratorio de matrices: rango 1
Un ejemplo inventado, W = [[1, 2], [3, 4]], A = [1, 2] (1 × 2) y B = [[0,5], [-1]] (2 × 1). Al multiplicar B por A obtenemos [[0,5; 1], [-1; -2]]. Con factor alpha/r = 1, W + BA = [[1,5; 3], [2; 2]]. Multiplicación de matrices y suma, no magia.
Al inferir, podemos cargar base más adaptador o fusionarlos. La fusión incorpora la modificación a W; luego se exporta y cuantiza. El GGUF de inferencia no es el checkpoint completo para continuar entrenando.
---PAGE---
# 26 · De FP32 a Q4_K_M
## Precisión de pesos y memoria de ejecución
FP32 es un formato de coma flotante de 32 bits (4 bytes), FP16 y BF16 usan 16 bits con diferentes repartos de exponente y precisión. La cuantización aproxima grupos de pesos mediante valores de menor precisión y escalas. Q4_K_M usa una combinación de tipos; no todos los pesos usan exactamente cuatro bits.
| Representación | Bytes teóricos por peso | 354.483.968 pesos |
|---|---:|---:|
| FP32 | 4 | 1.352 MiB |
| BF16 / FP16 | 2 | 676 MiB |
| 8 bits ideal | 1 | 338 MiB |
| 4 bits ideal | 0,5 | 169 MiB |
Los pesos originales se almacenan en BF16; nuestras inferencias de control con PyTorch pueden convertirlos a FP32. Los GGUF A/B Q4_K_M generados ocuparon 229.317.312 bytes ≈ 219 MiB, más que el cálculo ideal por escalas, tipos mixtos y metadatos. No es memoria total de ejecución.
:::FLOW Base + LoRA | Fusión | GGUF F16 | Cuantización | CPU local
Al ejecutar, hay memoria para pesos, buffers del runtime, cachés de contexto, sistema operativo y otros programas. RAM disponible no es RAM total. En nuestro kit la guardia pide 1,85 GiB libres al comenzar y 0,60 durante. Es un umbral experimental, no requisito universal.
### Lo que gana y lo que puede perder
Menos almacenamiento y ancho de banda; posible reducción de RAM y cambios de velocidad. La exactitud puede cambiar, pero no se deduce del número de bits. Para aislarlo habría que comparar la misma fusión en FP32/F16, Q8 y Q4_K_M con misma plantilla, entradas, semillas y criterios. Aún no se efectuó esa comparación controlada de extremo a extremo.
---PAGE---
# 27 · Del entrenamiento a la respuesta
## Entrenar, validar, probar y generar
:::FLOW Datos train | Ajustar LoRA | Validación | Elegir checkpoint | Test reservado
En E014-A el objetivo era continuar texto; B añadió diálogo, identidad, ejemplos de evidencia y replay. Una época recorre el conjunto de entrenamiento. Se calcula la pérdida de los tokens objetivo, retropropagación estima gradientes, y AdamW actualiza los pesos del adaptador con un learning rate. Un checkpoint guarda un estado; la validación orienta cuál conservar. Test se usa después de seleccionar.
Si NLL media = 2,30, la perplejidad es exp(2,30) ≈ 9,97. Es un indicador de predicción de tokens, no un número de errores ni una medida directa de comprensión. Un modelo puede mejorar NLL y empeorar una respuesta libre.
## Inferencia: no se entrenan pesos
:::FLOW Contexto y system | Logits | Muestreo | Token nuevo | EOS o límite
La plantilla de chat separa roles. El modelo predice token a token; temperatura modifica la distribución, top-k conserva los candidatos con puntuaciones más altas, top-p restringe masa acumulada y repeat penalty modifica puntuaciones para penalizar repeticiones. Una semilla permite repetir condiciones de muestreo dentro del mismo entorno. Ninguna de esas opciones verifica hechos.
El token EOS de esa revisión es <|im_end|> (ID 7); al aparecer, el runtime termina y suele ocultarlo en el texto visible. Llegar al máximo de 128 tokens no significa que se hayan generado 128 palabras; puede significar que nunca hubo cierre natural.
**Trigrama:** C1 cuenta secuencias de tres palabras consecutivas, no los tokens internos de LFM. Si «la puerta cierra» aparece dos veces, se cuenta una repetición. La métrica es (número de tripletas - tripletas distintas) / número de tripletas. Cero no garantiza una respuesta correcta.
---PAGE---
# 27A · Qué significan las variables de entrenamiento
## El error dirige el ajuste
La pérdida de una predicción de token es -ln(p del token objetivo). Si el modelo da probabilidad 0,6 al token que debía aparecer, la pérdida es aproximadamente 0,511; si da 0,1, es 2,303. La NLL (negative log-likelihood) es la media de esas pérdidas, sobre los tokens que se decidió supervisar. Se debe comparar en las mismas condiciones.
| Concepto | Función |
|---|---|
| Gradiente | Indica cómo cambia la pérdida al variar los pesos. |
| Learning rate | Escala el tamaño de la actualización. |
| AdamW | Optimizador que combina estimaciones de gradientes y regularización. |
| Dropout | Durante entreno, omite aleatoriamente activaciones para reducir dependencia. |
| Batch | Conjunto de ejemplos para una actualización. |
| Época | Recorrido del conjunto, no una única actualización. |
| Replay | Reutiliza datos anteriores para preservar capacidades. |
En un ejemplo de descenso simple, si un peso vale 0,8, su gradiente es 0,2 y la tasa 0,1: peso nuevo = 0,8 - 0,1 × 0,2 = 0,78. AdamW usa más información que esta regla básica; el ejemplo enseña el sentido del ajuste. En LoRA únicamente cambian los parámetros A/B.
## Cómo elegir un checkpoint
Ejemplo inventado: época 1, pérdida train 2,8 y validación 3,0; época 2, train 2,4 y validación 2,7; época 3, train 2,0 y validación 2,8. Si el criterio es menor pérdida de validación, se conserva época 2 aunque la última haya aprendido más del train. Eso puede evitar sobreajuste. Después se evalúa en test reservado y se leen respuestas.
**Contexto frente a aprendizaje:** incorporar una instrucción o una memoria cambia los tokens de entrada, pero no modifica los tensores. Actualizar LoRA sí cambia la función aprendida. Guardar una conversación en SQLite modifica la memoria externa y no entrena por sí mismo al SLM.
---PAGE---
# 28 · E014-C1: laboratorio de inferencia
## Cambiar parámetros, no pesos
| Perfil | Temperatura | Penalización |
|---|---:|---:|
| P0 | 0,45 | 1,15 |
| P1 | 0,70 | 1,15 |
| P2 | 0,45 | 1,00 |
El nuevo cuaderno C1 usa el modelo base fijado, o un adaptador compatible del lector. Con seis preguntas, tres semillas y tres perfiles son 54 respuestas. SMOKE=True prueba una pregunta, una semilla y tres configuraciones. Evaluación ciega significa ocultar qué modelo produjo cada respuesta al comparar calidad.
Colab CPU, 29/12: se ejecutó el smoke completo con la base pública. 3/3 respuestas terminaron con EOS, ninguna respetó el inicio literal pedido. Cuatro controles automáticos del notebook pasaron. No se reentrenó y no se ejecutó todo el banco en CUDA. Ver docs/E014.md.
## Experimento para el lector
1. Abre C1 desde el catálogo del README (Open in Colab).
2. Ejecuta el smoke y revisa el JSONL, la pregunta y la respuesta exacta. Después amplía al banco sintético.
3. Compara cierre, repetición, fidelidad al enunciado, contenido y coste. En ficción, valora sorpresa y consecuencias sin confundirlas con verdad documental. Usa test distinto del utilizado para ajustar parámetros.
## Dos rutas, una sola Hija (propuesta)
:::FLOW Selector | Elegir modo: hechos O ficción | Respuesta + memoria separada
En modo factual, el sistema no debería convertir ausencia de evidencia en afirmación; en ficción, puede inventar relaciones y acontecimientos con libertad sin contaminar la memoria factual. Probar cambios de modo durante conversaciones completas. La propuesta no está validada de extremo a extremo.

---PAGE---
# G1 · Diccionario ampliado / A–C
**Cómo usarlo:** busca el término y vuelve a la sección indicada entre paréntesis. Los ejemplos inventados sirven para comprender el mecanismo, no son resultados experimentales.
:::G **Ablación:** retirar o cambiar un componente mientras se mantienen las demás condiciones, por ejemplo vaciar el historial para medir su aporte. (02, 19)
:::G **Abstención:** salida que reconoce que no hay suficiente confianza o evidencia. No es lo mismo que acertar: también puede omitir una respuesta correcta. (08, 21)
:::G **Acción / agente:** una acción cambia o consulta un estado; un agente selecciona acciones según objetivos, observa resultados y puede volver a actuar. Una respuesta del SLM por sí sola no ejecuta una acción. (04, 20)
:::G **AdamW:** optimizador que ajusta pesos con estimaciones del gradiente y una penalización separada sobre los pesos. (27A)
:::G **Adaptador LoRA:** matrices auxiliares entrenables A y B que producen una actualización de los pesos de la base sin ajustarlos todos. En nuestra voz, 184 tensores y 2.998.272 parámetros. (25)
:::G **Alpha de LoRA:** factor de escala de la actualización, alpha/r. En E014, 16/8 = 2. No confundir con la tasa alpha de aprendizaje de una política. (20, 25)
:::G **Alucinación:** respuesta que afirma algo inventado o no respaldado como hecho. En ficción, inventar deliberadamente no es un fallo; sí lo es quebrar las condiciones de la escena o contaminar registros reales. (28)
:::G **Aprendizaje por contexto (in-context learning):** usar ejemplos e instrucciones de la entrada para adaptar la respuesta actual sin modificar pesos. No es fine-tuning. (13, 27A)
:::G **Asociación:** vínculo propuesto entre conceptos por un modelo o algoritmo; puede sugerir una búsqueda, sin demostrar una afirmación. (18, 19)
:::G **Atención / Q, K, V:** mecanismo que calcula pesos entre posiciones de una secuencia mediante consultas (Q), claves (K) y valores (V). Es diferente de la tabla Q de decisión. (24, 24A)
:::G **Baseline / referencia:** sistema con el que se compara un candidato, como el modelo preentrenado sin nuestro LoRA o un recuperador BM25. (06, 14)
:::G **Batch:** grupo de ejemplos procesados antes de una actualización; acumulación de gradientes permite varios grupos antes de dar un paso. (27A)
:::G **BCE:** pérdida de entropía cruzada binaria, penaliza probabilidades incorrectas en etiquetas 0/1. (18, 19)
:::G **BF16 / BFloat16:** flotante de 16 bits, con rango similar a FP32 y menos dígitos significativos. Es el formato guardado por la base LFM. (24, 26)
:::G **BM25:** algoritmo de ranking textual que usa coincidencias de consulta, frecuencia, rareza y longitud de los documentos. No certifica verdad. (06, 22)
:::G **Caché KV:** memoria que conserva claves y valores ya calculados en la atención para evitar recomputarlos al generar tokens posteriores. Crece con el contexto; una arquitectura híbrida puede tener otras cachés. (24A, 26)
---PAGE---
# G2 · Diccionario ampliado / C–E
:::G **Capa (layer) / bloque:** agrupación de operaciones y parámetros. Una capa oculta transforma vectores; un bloque LFM incluye varios submódulos, no una única neurona. (18, 24)
:::G **Causal (modelo de lenguaje):** predice tokens futuros a partir de tokens anteriores; una máscara evita mirar posiciones futuras en atención. (24A)
:::G **Checkpoint:** copia de los pesos en un momento del entrenamiento; puede guardar además estados de optimizador y configuración para reanudar. No equivale necesariamente al último modelo. (13, 27)
:::G **CI (integración continua):** automatiza pruebas al cambiar código. En La Hija comprueba scripts, datos sintéticos y entrenamientos pequeños; un CI verde no certifica que la voz comprenda.
:::G **Clasificador:** modelo que propone una clase, por ejemplo «capacidad» o «desconocido». Un clasificador multietiqueta puede marcar varios conceptos a la vez. (18, 21)
:::G **Coherencia:** compatibilidad entre partes de una respuesta y su contexto; una frase puede ser creativa e incoherente con el resto. Se evalúa también con lectura humana. (28)
:::G **Colab:** servicio de cuadernos ejecutables en una máquina remota; puede asignar CPU o GPU. No es requisito de inferencia local. Un cuaderno .ipynb contiene celdas de código y documentación. (15, 28)
:::G **Contexto:** tokens que el modelo recibe en la petición actual (incluidos system, historial y pasajes). Límite de contexto no significa memoria persistente. (27A)
:::G **Convolución:** operación que combina información de una ventana local con pesos compartidos. LFM tiene bloques de convolución corta y de atención. (24, 24A)
:::G **Coocurrencia:** presencia conjunta de términos en fragmentos de un corpus. Es estadística; puede recuperar patrones útiles sin red neuronal. (10, 22)
:::G **Corpus / dataset:** conjunto de textos originales / ejemplos preparados para una tarea. Un corpus puede transformarse en instrucciones, etiquetas o pares. Separar fuentes antes de evaluar. (02, 13)
:::G **Cuantización:** aproximar pesos u otras variables mediante representaciones de menor precisión, con escalas y metadatos. Ahorra recursos; su efecto en exactitud se debe medir. (26)
:::G **Determinista:** produce el mismo resultado dada la misma entrada, estado y configuración; no significa verdadero ni que no use aprendizaje. Una red MLP congelada también puede calcular de forma determinista. (19)
:::G **DPO:** optimización directa de preferencias, ajusta el modelo para favorecer respuestas elegidas frente a rechazadas respecto de una referencia. No es verificación de hechos.
:::G **Dropout:** omisión aleatoria de activaciones durante entrenamiento como regularización. Se desactiva normalmente en inferencia. (27A)
:::G **Edge AI:** IA ejecutada cerca del usuario o dato, por ejemplo en la CPU de una laptop. Puede aprovechar internet cuando exista sin depender de él para sus funciones centrales. (16)
:::G **Embedding / incrustación:** vector numérico que representa una entrada. Puede ser una fila de la tabla de tokens de un modelo, o un vector de un texto para búsqueda semántica. No son necesariamente el mismo modelo. (22, 24)
:::G **EOS (End of Sequence):** token especial de fin. En LFM2.5-350M es <|im_end|> (ID 7). El runtime suele ocultarlo; no debe escribirse literalmente en la respuesta. (27)
---PAGE---
# G3 · Diccionario ampliado / E–L
:::G **Época (epoch):** recorrer una vez los ejemplos de entrenamiento. Tras cada época se puede medir validación y conservar un checkpoint anterior. (27A)
:::G **Epsilon:** probabilidad o criterio para explorar alternativas a la mejor acción conocida. No es confianza en una respuesta factual. (20)
:::G **Evidencia:** registro o fragmento concreto que permite contrastar una afirmación; ausencia de registro no demuestra que el hecho nunca pasó. Verificar también procedencia, fecha y contradicciones. (17, 23)
:::G **Exactitud (accuracy):** proporción de casos clasificados correctamente. Es la palabra para «acertabilidad» en una clasificación. En respuestas abiertas se necesitan otros criterios. No confundir con precisión de los pesos. (19, 21, 26)
:::G **F1:** media armónica de precisión y recall, 2PR/(P+R). Puede equilibrar errores y omisiones; comparar en el mismo banco. (19)
:::G **Fine-tuning:** adaptar pesos de un modelo preentrenado utilizando nuevos datos. LoRA es una técnica para hacerlo con pocos parámetros ajustables. (13, 25)
:::G **FP16 / FP32:** flotantes de 16 y 32 bits (2 y 4 bytes por valor). FP32 tiene aproximadamente siete cifras significativas; no significa siete decimales fijos. Convertir BF16 a FP32 no recupera los bits perdidos antes. (26)
:::G **FTS5:** extensión de SQLite para búsqueda en texto completo e índices de palabras. Puede usar BM25 como ranking. (06, 22)
:::G **Fusión (merge):** incorpora la modificación LoRA en las matrices de la base para obtener pesos completos. No es lo mismo que cuantizar estos pesos después. (25, 26)
:::G **GGUF:** formato de almacenamiento para ejecutar modelos en runtimes compatibles como llama.cpp. Puede incluir pesos de distintas precisiones, tokenizer y metadatos; no es un formato de entrenamiento completo. (14, 26)
:::G **Gradiente:** vector o tensor de derivadas de la pérdida respecto de los parámetros; señala la dirección local de crecimiento de esa pérdida. (18, 27A)
:::G **Guardia / umbral RAM:** comprueba memoria libre antes y durante una operación. En el kit de La Hija: 1,85 GiB antes de cargar voz, 0,60 durante. No son requisitos oficiales universales. (15, 26)
:::G **Inferencia:** aplicar un modelo ya entrenado a una entrada, sin modificar sus parámetros; en un SLM incluye prefill y generación token a token. (27)
:::G **Kiwix / ZIM:** lector y formato de archivo comprimido de contenido local, como una selección de Wikipedia. Indexación y consulta pueden funcionar sin internet tras la descarga. (16, 22)
:::G **Learning rate:** escala del paso de actualización durante entrenamiento. Un valor mayor no garantiza aprendizaje mejor; puede desestabilizarlo o provocar olvido. (27A)
:::G **Logit / logprob:** logit es una puntuación antes de normalizar; logprob es logaritmo de una probabilidad obtenida. La media de logprob de tokens puede comparar continuaciones bajo un protocolo fijo. (24A)
---PAGE---
# G4 · Diccionario ampliado / L–P
:::G **llama.cpp:** runtime de inferencia compatible con GGUF que permite ejecutar modelos en CPU y, cuando existe soporte, otras aceleraciones. No es el modelo Llama ni el entrenamiento de La Hija. (15, 26)
:::G **LLM / SLM:** modelos de lenguaje grandes / pequeños. No hay frontera universal por número de parámetros. La voz LFM2.5-350M es pequeña por escala y propósito. (04, 24)
:::G **Matriz / tensor:** matriz tiene dos ejes; un tensor puede tener cero (escalar), uno (vector), dos (matriz) o más. Los pesos se almacenan en tensores. Cantidad de tensores no equivale al total de parámetros. (18, 25)
:::G **Memoria externa:** datos registrados fuera de los pesos (por ejemplo SQLite). Puede guardarse, corregirse y consultarse tras reiniciar. Distinta de contexto y pesos. (05, 27A)
:::G **MiniLM / NLI:** en E13, MiniLM multilingüe congelado clasifica si una premisa respalda, contradice o es neutral respecto a una hipótesis. Una categoría con puntuación alta puede ser errónea. (11, 23)
:::G **MLP (perceptrón multicapa):** red de capas con matrices, sesgos y activaciones no lineales. Nuestra asociación inicial es 49 → 16 → 24, no un modelo de lenguaje generativo. (18)
:::G **Modelo base / preentrenado:** pesos publicados por el proveedor antes de nuestra adaptación. Puede ser experto en algunas tareas y fallar en otras. No fue entrenado por nosotros desde cero. (13, 24)
:::G **MRR:** promedio del recíproco del rango de la primera respuesta pertinente; si aparece en posición 2, aporta 1/2. (06, 22)
:::G **Muestreo:** seleccionar un token según una distribución de candidatos en vez de escoger siempre el máximo; temperatura y otras opciones alteran dicha distribución. (24A, 27)
:::G **n (tamaño muestral):** número de casos o respuestas de un grupo de prueba; EOS 18/18 significa 18 respuestas terminaron naturalmente de 18 medidas, no 18 tokens. (28)
:::G **N-grama / trigrama:** secuencia consecutiva de n elementos. C1 cuenta tripletas de palabras, no IDs de tokens; 0 % repetidos no garantiza acierto. (27, 28)
:::G **Neurona:** unidad de cálculo que combina entradas mediante pesos, sesgo y activación. Una neurona tiene varios parámetros; dos conceptos no equivalen necesariamente a dos neuronas internas. (18)
:::G **NLL:** media de la pérdida logarítmica negativa para los tokens supervisados. Perplejidad = exp(NLL). (27A)
:::G **ONNX:** formato portable para representar modelos computacionales; útil para ejecutar clasificadores y otras redes sin el framework de entrenamiento original. (23)
:::G **Parámetro:** cada número ajustable del modelo. El LFM base almacena 354.483.968 valores en 148 tensores; LoRA añade matrices pequeñas. (24, 25)
:::G **Perplejidad (PPL):** exp(NLL media), mide qué tan bien predice tokens objetivo. Menor en el mismo conjunto es mejor predicción; no prueba coherencia ni veracidad. (14, 27)
---PAGE---
# G5 · Diccionario ampliado / P–R
:::G **Peso / sesgo (bias):** peso multiplica una entrada, sesgo suma un valor antes de aplicar una activación. Ambos pueden ser parámetros entrenables. (18)
:::G **Precisión (precision, métrica):** TP/(TP+FP), fracción de predicciones positivas correctas. Precisión numérica es otra cosa: bits y error al representar un número. Exactitud es una tercera medida. (19, 26)
:::G **Preferencia humana / prueba ciega:** comparar salidas sin mostrar qué modelo las produjo, anotando criterios; no ocultar la pregunta ni los hechos que se evalúan. (28)
:::G **Prefill / generación:** prefill procesa el contexto inicial; generación produce nuevos tokens. TTFT mide espera hasta el primero y tok/s la tasa de generación. No confundir con el tiempo total. (27)
:::G **Prueba (test):** conjunto reservado que se mide después de entrenar y seleccionar. Usarlo para elegir el checkpoint lo convierte en otro conjunto de validación. (27A)
:::G **Q-learning / bandido contextual:** técnicas que actualizan valores de acciones a partir de recompensas. Q-learning usa estimación futura; el bandido contextual de E03 aprende recompensa inmediata. (20)
:::G **Q4_K_M / Q8:** familias de cuantización aproximadamente 4 y 8 bits por peso. Q4_K_M usa tipos mixtos y escalas; no equivale a exactamente medio byte por cada valor. (26)
:::G **RAG:** generación aumentada por recuperación. Buscar pasajes y añadirlos al contexto de una voz; un resultado recuperado no garantiza que el modelo lo use correctamente. (22)
:::G **RAM / VRAM / RSS:** memoria principal / memoria de GPU / memoria residente del proceso. Tamaño en disco, RAM libre y pico de RAM miden cosas diferentes. (26)
:::G **Rango (rank, LoRA):** dimensión interna r de la actualización BA; r = 8 en E014. Determina capacidad de ajuste y número de parámetros de los factores. No es el rango máximo del contexto. (25)
:::G **Recall:** proporción de etiquetas relevantes recuperadas entre todas las reales. Recall@k: recuperación entre los primeros k candidatos. (19)
:::G **Recompensa / retorno:** señal numérica que evalúa la consecuencia de una acción; retorno puede sumar recompensas durante varios pasos. No es una etiqueta de lenguaje. (20)
:::G **Recuperador / reranking:** busca candidatos y un reranker los vuelve a ordenar según otro criterio. Seleccionar relevancia no demuestra evidencia. (22, 23)
:::G **Red congelada:** mantiene pesos fijos durante inferencia y contrastes. Sus salidas cambian con las entradas; no se adapta por gradientes hasta descongelarla y entrenarla. (19)
:::G **Reentrada:** volver a consultar un módulo o recorrer un concepto anterior en una ruta; permite explorar alternativas, pero necesita límites para evitar ciclos improductivos. (10)
:::G **Replay / retención:** reutilizar ejemplos anteriores / conservar rendimiento anterior al aprender algo nuevo. El ajuste puede mejorar una tarea y causar regresión en otra. (09, 27A)
:::G **Runtime / selector:** código que coordina módulos y estados de ejecución / decide qué ruta proponer. No tiene por qué usar red neuronal ni voz en cada consulta. (17, 21)
---PAGE---
# G6 · Diccionario ampliado / S–Z
:::G **Safetensors:** formato de tensores con cabecera de nombres, tipos y dimensiones; permite contar valores sin cargar todo el modelo. No ejecuta código de pickle al deserializar. (24, 25)
:::G **Semilla (seed):** valor inicial de un generador pseudoaleatorio. Ayuda a repetir condiciones, aunque cambios de hardware, bibliotecas o algoritmos pueden alterar resultados. (27)
:::G **SFT (supervised fine-tuning):** ajuste supervisado usando respuestas o continuaciones objetivo. LoRA puede aplicarse durante SFT. (13, 27A)
:::G **Sigmoid / tanh / softmax:** funciones que transforman valores. Sigmoid a (0,1) por salida; tanh a (-1,1); softmax distribuye una suma total de 1 entre clases o tokens. (18, 21, 24A)
:::G **Smoke test (prueba rápida):** ejecutar un recorrido pequeño de extremo a extremo para detectar fallos de instalación, carga o salida. C1 usa una pregunta y tres perfiles; no es una prueba de calidad general. (28)
:::G **SQLite:** motor de base de datos local sin servidor dedicado. Organiza registros y permite consultas SQL. FTS5 indexa texto completo. (22)
:::G **System prompt:** instrucciones privilegiadas que se añaden al contexto de chat. Ayudan a orientar identidad y comportamiento; no son pesos entrenados ni una garantía de obediencia. (13, 27)
:::G **Teacher forcing:** durante entrenamiento o valoración de una continuación fija, alimentar al modelo los tokens previos correctos en vez de sus propias muestras; permite calcular sus probabilidades. No predice directamente la calidad de generación libre.
:::G **Temperatura:** divide logits por T antes del muestreo. Elevar T suele aplanar probabilidades y aumentar variedad; bajarla tiende a concentrarlas. No verifica hechos. (27, 28)
:::G **Token / tokenizador:** unidad de texto representada por un ID / algoritmo que transforma texto en IDs y viceversa. Un token no siempre es palabra ni letra. (24)
:::G **Tokens de salida / límite máximo:** máximo de tokens nuevos que puede generar; llegar a 128 sin EOS indica un corte por presupuesto, no necesariamente una respuesta concluida. (27)
:::G **Top-k / top-p / repeat penalty:** restricciones por número de candidatos, masa acumulada de probabilidad y penalización de repetición en muestreo. No cambian pesos. (27)
:::G **Train / validación:** train ajusta pesos; validación orienta hiperparámetros y selección de checkpoint. Test queda reservado. (27A)
:::G **TTFT / latencia E2E:** tiempo hasta primer token / tiempo completo de principio a fin. Medir ambos y RSS permite comparar experiencia y recursos. (26)
:::G **Umbral:** mínimo para aceptar una propuesta (por ejemplo una clase del selector) según una regla; un score alto no equivale a probabilidad calibrada de verdad. (21, 23)
:::G **Ventana de contexto:** cantidad máxima de tokens que el runtime permite usar en una generación. No equivale a recordar todo lo vivido; influye en memoria y velocidad. (26, 27)
:::G **ZIM:** archivo comprimido consultable offline con un lector como Kiwix; almacenamiento no equivale a memoria de ejecución. (16)
