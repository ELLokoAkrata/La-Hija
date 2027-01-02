# Estado público · La Hija
E01–E07 ejecutadas como experimentos; M1 abierto. Código GPL-3.0, CI comprueba procedimientos sintéticos. E05 recuperación mejor que red asociativa en banco piloto; E06-I/II empate reglas/redes, III mejora morfológica sin comprensión semántica. E07 memoria guardada 34/60 vs 24/60; E07-II replay+memoria 49/54 vs 38/54 pero tres errores históricos impiden promover a motor por defecto. Bancos E06–E07 reproducibles, un checkpoint sintético revisado; replay del visitante sin llamada externa. Nada de corpus/pesos privados. E04 chat sigue aislado. Pendiente banco humano independiente, flujo integrado, recursos en destino, M2–M5. Ver docs/E05.md y docs/E06-E07.md.

E11-A: candidato público de exploración de relaciones con 12 fragmentos sintéticos, ocho controles de contrato y voz apagada. E08–E10 investigaciones privadas; E10 pausado tras 46/48 independiente con dos fallos. Revisión privada y prueba de Lenovo del port público pendientes; M1 abierto. Ver docs/E11.md.

E12–E13: diagnóstico de verificación semántica. LFM 6/20 tras reparar formato; MiniLM FP32 5/10 en lectura humana, regla 3/10, dos falsos respaldos. No promover. Guía y demo NLI sintética opcional; métricas privadas no reproducibles con la demo. M1 abierto. Ver docs/E12-E13.md.

E014-A/B: LFM2.5-350M + LoRA (~3 millones de parámetros entrenables). B mejora PPL conversacional frente a A (13,30→9,20) y regresa parcialmente en retención (21,63→23,29). GGUF ~219 MiB; Lenovo 33–38 tok/s con system prompt; identidad/creatividad aún frágiles. No integrar por esta sola evidencia. Colab didáctico sintético, sin corpus ni pesos privados. Siguiente: evaluar recuperación con voz B controlada y abstención. Ver docs/E014.md. M1 abierto.

Kit E014 Windows x64: Colab empaqueta un GGUF y scripts CPU offline con llama.cpp oficial verificado; Python 3.11+, guardia RAM 1,85/0,60 GiB. Siete controles de fixtures en Linux y empaquetado con GGUF simulado. Lenovo: B real 44,2 tok/s, tres BAT completan. No se repitió el notebook íntegro en GPU. Ver docs/E014.md.

28/12/2026: revisión 2 del roadmap. M1 prioriza conversación offline y memoria personal; M2 biblioteca local consultable (Kiwix/ZIM candidato, no implementado); M3 exploración y entrenamiento paralelo, M4 herramientas autorizadas, M5 cooperación opcional. Ningún hito cerrado ni nueva capacidad integrada. Resultados E históricos intactos. Ver docs/ROADMAP.md.

29/12: E014-C1 smoke CPU Colab 3/3 EOS, ZIP verificado; sin entrenar. Cuaderno v0.14.1: 38 páginas, glosario 100.


01/01/2027 CLI v0.1 RC: interfaz slash, modos, guardia de RAM y métricas. 39 controles Linux y smoke CPU real; edición pública Windows pendiente. Sin pesos incluidos. Contexto conversacional aún frágil. Ver experimentos/cli/README.md.
