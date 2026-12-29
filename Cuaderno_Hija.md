# LA HIJA
## Cuaderno público de investigación · v0.13
**EsquizoAI / El Loko Akrata × Psycho-Dot**
IA local para máquinas pobres

> La inteligencia artificial no se reduce a un chatbot, un LLM ni una AGI.

### ¿Estamos construyendo una IA?
Sí: un sistema experimental de inteligencia artificial especializado. El primer componente es una red neuronal asociativa entrenada con ejemplos. Otro aprende acciones mediante recompensas. Hay prototipos aislados de voz con SLM congelado y adaptado con LoRA. No hay un agente autónomo integrado.
La cuestión que nos interesa es cuánto podemos construir y verificar en una máquina modesta, sin una GPU dedicada y sin que cada experimento dependa de una API de pago. No pretendemos competir con un modelo de frontera. Queremos estudiar cómo se construye un comportamiento a partir de datos, memoria, decisiones y consecuencias.
### ¿Para quién?
Estudiantes, personas autodidactas, creadores e investigadores con recursos computacionales limitados. Quienes quieran ver los cálculos, modificar las condiciones y repetir el resultado. El proyecto nace de El Loko Akrata y Psycho-Dot; otras personas, agentes y herramientas pueden participar mediante aportes verificables.
> δ → Δ → Ψ → Δ′ → reentrada. Una transformación altera las condiciones de la siguiente.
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
