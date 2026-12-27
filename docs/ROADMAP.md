# LA HIJA // Roadmap M1–M5
Objetivo: IA local y especializada en datos propios, rápida, económica, reproducible y ampliable. Empezamos bajo restricciones de hardware y un corpus pequeño; no imponemos un límite artificial al crecimiento. No buscamos una IA universal ni medimos solo estilo de respuesta.

## M1 · Validación híbrida (EN CURSO)
Etapas I–V iniciales ejecutadas: MLP, experimentos de memoria/decisión y primera voz congelada. La demo de tres casos mostró que la recuperación y La Hija resolvieron el recuerdo y preservaron la ambigüedad; aún no hay superioridad demostrada sobre recuperación simple.
- Contrato de prueba a fijar antes de evaluar: consultas nuevas sobre datos propios autorizados, con respuestas esperadas o rúbricas; partición sin fuga por grupo/entidad/trayectoria. Casos de dato exacto, ausencia, conflicto, asociación y lenguaje. Piloto mínimo propuesto de 30 casos variados; después ampliar y replicar con semillas y corpus distintos.
- Controles: respuesta directa si corresponde; SLM solo; SLM + recuperación; SLM + misma recuperación/selector + MLP. Mismo modelo, condiciones de inferencia, recibos y criterios. Alternar orden y distinguir carga fría/caliente.
- Métricas: exactitud factual, abstención apropiada, atribución, asociaciones pertinentes y falsas, utilidad rubrica ciega, p50/p95 latencia, tokens y pico/ mínimo RAM. Repetir y conservar resultados negativos.
- Criterio de cierre a concretar tras la línea base (sin mirar el test): una mejora repetida de utilidad o coste sin degradar exactitud y seguridad por encima de tolerancias acordadas; si no, documentar y rediseñar. No forzar una victoria de MLP.

## M2 · Activación selectiva (PENDIENTE)
Elegir entre consulta directa sin modelo lingüístico, inferencia de la red propia, recuperación y generación SLM. Comparar contra invocar el SLM siempre. Cierre: medir proporción de consultas satisfechas sin SLM, precisión no inferior a tolerancia acordada, ahorro latencia/RAM/energía aproximada; errores llevan a escalación/abstención. Mantener recursos acotados y guardián verificable; perfiles configurables de RAM/CPU/contexto.

## M3 · Voz especializada (PILOTOS E014; NO CERRADO)
SLM intercambiable, congelado por defecto. Probar alternativas pequeñas y adaptación ligera (p. ej. LoRA) si los errores son repetitivos y los datos suficientes; desde cero solo con presupuesto y controles comparativos. Cierre: beneficio reproducible sobre modelo congelado, con prueba reservada, regresiones, tiempo de entrenamiento, huella y licencias. No presupone que activar arbitrariamente capas de un modelo denso sea eficiente.

## M4 · Sistema entregable (PENDIENTE)
Runtime: chat, memoria, red, selección de voz y herramientas acotadas con permisos; Lab: preparación autorizada de datos, entrenamiento, evaluación, registro y rollback; documentación y comandos de instalación/ejecución sin depender de datos privados ni servicios pagados. Cierre: otra persona puede instalar, importar datos propios, entrenar, evaluar, conversar y recuperar una versión anterior siguiendo una guía reproducible.

## M5 · Escalabilidad (PENDIENTE)
Ampliar tamaños de corpus, modelos y recursos; mantener configuración mínima. Cierre: curva reproducible de tamaño/calidad/coste/latencia; no imponer un techo al corpus ni deteriorar inadvertidamente perfiles de hardware modestos.

## Dos niveles de progreso
| Nivel | Identificador | Función | Cierre |
|---|---|---|---|
| Etapa experimental | E01, E02, E03, E04… (I, II, III, IV en registros previos) | Construir o contrastar un mecanismo | Ejecución y evidencia registradas, aun si la hipótesis falla |
| Milestone | M1, M2, M3, M4, M5 | Alcanzar un objetivo del sistema | Criterios de aceptación satisfechos y revisión explícita |
E01–E05 ejecutadas; M1 abierto. [E05](E05.md) no demuestra ventaja de MLP sobre búsqueda simple; E06 propone verificación y activación selectiva con casos nuevos. No renombrar registros históricos.

E06–E07 completadas como investigación del M1: clasificación, transferencia y replay. M1 requiere todavía consultas humanas e integración/medición en destino; no cambiar milestone por un resultado sintético.

E08–E10 permanecen privados; E10 investigación de recibos pausada. E11-A estudia relaciones y reentrada; el port público solo demuestra el procedimiento con un corpus sintético. No cierra M1 ni acredita superioridad de la red. [E11](E11.md).

E12–E13: formato válido no garantiza acierto. MiniLM solo candidato de triage. Sigue pendiente combinar reglas, recuperación y segunda opinión con abstención; medir calidad, falsas aceptaciones, coste, consultas resueltas sin modelo y regresiones. [E12–E13](E12-E13.md).

E014-A/B: primeros pilotos de voz especializada mediante LoRA sobre LFM2.5-350M preentrenado, exportación Q4_K_M e inferencia en Lenovo. Pérdida conversacional menor con B, regresión parcial de retención, errores de identidad y creación. M1 sigue abierto; E014 no satisface M3 aún. El siguiente ensayo propone medir aporte de la voz junto a recuperación/evidencia y control sin voz. [E014](E014.md).
