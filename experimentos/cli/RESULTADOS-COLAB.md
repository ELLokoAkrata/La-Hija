# Colab de uso inmediato · validación CPU
Fecha: 2 enero 2027. Notebook `La_Hija_Colab.ipynb`, sin entrenamiento. Ejecución real de todas sus celdas de Python en Linux x64 de la nube, utilizando las rutas del cuaderno: descarga pública de siete archivos de código/dependencias, tar del runtime b13735 (24.846.639 bytes) y C2a (229.317.312 bytes), con SHA de los nueve artefactos y lock del runtime comprobados. **No se ejecutó aún dentro de una VM Colab**: el smoke se hizo en Linux con las mismas celdas.

| Comprobación | Resultado |
|---|---|
| C2a conversación, perfil Hija | stop, 60 tokens, 413,6 MiB RSS |
| C2a comparación, sin system explícito | stop, 76 tokens, 408,2 MiB RSS |
| C2a comparación, neutro | stop, 75 tokens, 409,7 MiB RSS |
| C2a comparación, Hija | stop, 38 tokens, 413,9 MiB RSS |
| GGUF externo LFM2.5-350M original, ruta personalizada y SHA | stop, 86 tokens, 408,3 MiB RSS |
| Recuperar «memoria» en corpus sintético | FTS5 devuelve JSON/SQLite, SLM sin cargar |
| Cálculo 19+58 | 77 sin modelo |
| Liberación | servidor propio detenido |

Configuración: CPU 2 hilos, contexto 1024, temperatura 0,3, semilla 42, máximo 96 tokens; perfiles de comparación independientes. Misma pregunta «¿Quién eres?» para tres perfiles; sin system explícito se envía solo el mensaje de usuario, la plantilla interna del modelo puede intervenir.
- Sin system: respuesta genérica.
- Neutro: inventó cifras sobre su entrenamiento.
- Hija: menciona a Psycho-Dot y El Loko Akrata, pero confunde su nombre con EsquizoAI.
- En la primera pregunta sobre capacidades, el perfil Hija afirmó generar imágenes, capacidad no implementada. El texto generado **no demuestra capacidad**.

El smoke prueba carga, ejecución, métricas, descarga y alternativas de selección; no prueba comprensión ni robustez. Los pesos no cambian, y el notebook no activa Drive, GPU, registro persistente ni cuentas privadas.
