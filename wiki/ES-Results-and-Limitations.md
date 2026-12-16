🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · **Español** · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Resultados y limitaciones

Esta página reúne los resultados medidos hasta ahora para NRA, cómo se obtuvieron y los límites del proyecto. Se basa en las páginas en turco [TR-Sonuclar-ve-Degerlendirme](TR-Sonuclar-ve-Degerlendirme) y [TR-Durum-ve-Sinirliliklar](TR-Durum-ve-Sinirliliklar); versiones más detalladas en inglés: [Results and Evaluation](EN-Results-and-Evaluation) y [Status and Limitations](EN-Status-and-Limitations). Los identificadores entre corchetes (por ejemplo, [D-05]) remiten a filas del registro de evidencias [`reports/management-review/NRA_EVIDENCE_REGISTER.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/reports/management-review/NRA_EVIDENCE_REGISTER.md).

**En resumen:** el enrutamiento funciona correctamente en todas las consultas probadas; enseñar con nombre aporta una ganancia clara; pero **no se ha demostrado** que NRA sea mejor que los métodos consolidados, y el aprendizaje sin nombre es débil. Los grupos de resultados se midieron en condiciones distintas; no relacione directamente sus cifras entre sí.

---

## 1. Pautas de lectura

| Grupo de evidencia | Datos | Repeticiones | Confianza |
|---|---|---|---|
| A. Simulación v0.1 | Mundos sintéticos, 16 rasgos definidos a mano | 5 semillas de prueba (2000–2004); 5 y 3 en el aprendizaje | Alta |
| B. Comparación | Los mismos mundos sintéticos | 10 semillas de prueba (9000–9009), de uso único | Alta |
| C. Extensiones v0.2 | Formas de objetos sintéticos pasadas por ResNet-50 (48 + 12) | Una ejecución, un único orden de flujo | Media |
| D. Cámara real | En un escritorio, un solo usuario | Una sesión cada una | Baja |

- «Exactitud» no significa lo mismo en todas partes. En el mundo sintético, la «exactitud de categoría real» (estricta) asocia un concepto a una categoría mediante una **regla de mayoría** (véase 3.3). En la prueba de imágenes, exactitud significa dar el nombre correcto.
- Los resultados sintéticos no se generalizan a datos reales.

## 2. Simulación v0.1

Fuente: `docs/tr/NRA_v0.1_Simulasyon_Raporu.md`; salidas brutas en `results/run_full/`. Especificación 0.1.0, parámetros congelados; en los mundos de prueba no se ajustó ningún parámetro.

### 2.1 Exactitud: el mismo resultado que la búsqueda exhaustiva [D-01]

En el régimen exacto (presupuesto ilimitado), el resultado de NRA se comparó con una búsqueda exhaustiva que examina cada concepto uno a uno.

| Grafo | Conceptos | Semillas × consultas | Equivalentes |
|---|---|---|---|
| Construido (DAG) | 100 | 5 × 300 | 1500 / 1500 |
| Construido | 1000 | 5 × 300 | 1500 / 1500 |
| Construido | 10 000 | 5 × 300 | 1500 / 1500 |
| Aprendido, mundo de 100 categorías | 79–92 | 5 × 200 | 1000 / 1000 |
| Aprendido, mundo de 1000 categorías | 89–145 | 3 × 200 | 600 / 600 |
| **Total** | | | **6100 / 6100** |

### 2.2 Escalado: visitas y saltos [D-02]

Régimen exacto, grafos construidos, media de 5 semillas:

| Conceptos | Visitas por consulta | Proporción respecto a la búsqueda exhaustiva | Saltos (sin agrupar) | Saltos (agrupación completa) |
|---|---|---|---|---|
| 100 | 8,8 | 8,8 % | 33,9 | 30,7 |
| 1000 | 72,4 | 7,2 % | 441,7 | 302,3 |
| 10 000 | 642,1 | 6,4 % | 5819,6 | 2916,2 |

- Exponente de crecimiento de las visitas **α = 0,94 ± 0,07**: algo mejor que la búsqueda exhaustiva, pero casi lineal con el número de conceptos.
- Exponente de saltos de los mensajes de control **1,13 ± 0,08** (sin agrupar): por encima de lo lineal. Con agrupación completa de las retransmisiones, 1,00.
- Con el máximo real de la subred (cota oráculo), el mismo protocolo daría α ≈ 0,32. Según el informe, el cuello de botella no es el protocolo, sino la holgura de la envolvente en caja.
- **Rama experimental** (envolvente funcional por tramos, mejor rama primero; 14.12 en el borrador 0.2, pendiente de aprobación): con 10 000 conceptos, las visitas bajan de 640 a **131** y el exponente de 0,94 a 0,74. A cambio: 16,5 veces más memoria de envolvente por entrada.

![G2/G7 Número de conceptos y coste de consulta](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g2_g7_kavram_sorgu_maliyeti.png)

*G2/G7: grafos construidos; fuente `results/run_full/constructed_*.json` (rótulos en turco).*

### 2.3 Régimen con presupuesto

El objetivo «≥ 95 % de Recall@1 con menor coste» **no se cumplió en la rama de producción**. Por ejemplo, con 10 000 conceptos y presupuesto 128, Recall@1 es 0,012; el presupuesto que alcanza el 100 % (32 → 1024, iterativo) cuesta 1563 visitas, más que el régimen exacto (642).

### 2.4 Aprendizaje incremental sin nombre [D-03, D-04]

| Mundo | Encuentros | Conceptos aprendidos | DCR | Exactitud (estricta) |
|---|---|---|---|---|
| 100 categorías (5 semillas) | 10 000 | 86,4 ± 5,7 | 0,497 | 0,397 ± 0,045 |
| 1000 categorías (3 semillas) | 40 000 | 124,7 ± 31,0 | 0,305 | 0,070 ± 0,039 |

- Un grafo **construido** a partir de la jerarquía real alcanza 0,855 en los mismos mundos (100 categorías). La baja exactitud no viene de la búsqueda, sino de los conceptos aprendidos.
- DCR ≈ 0,50: aproximadamente la mitad de los conceptos nacidos se abrieron para una categoría que ya tenía concepto (duplicado).
- Con 1000 categorías, el 49 % de los encuentros quedó en la zona inexplicada.
- En los grafos aprendidos nunca se formó un concepto con varios padres [B-15].
- El informe de comparación da 0,424 para 100 categorías; la diferencia se debe al conjunto de semillas (simulación: 5 semillas; comparación: 10 semillas de prueba distintas).

### 2.5 Conservación del conocimiento antiguo [D-07]

La exactitud flexible de las categorías introducidas pronto bajó de **0,735 a 0,523** a medida que llegaban categorías nuevas (de 3000 a 12 000 encuentros, 3 semillas). El informe atribuye parte de ello a que los conceptos nuevos comparten la región de los antiguos; no se aisló si hay un deterioro permanente. La afirmación «aprende sin dañar lo anterior» **no queda respaldada** por estos datos.

### 2.6 Asociación y cota del lift [D-08, B-10]

La cobertura de la cota inferior de confianza del lift está por debajo del 95 % nominal (`DIRECT` 0,71, `SUBTREE` 0,86; solo mundos de desarrollo). No se midió la **utilidad** de la asociación ni de la memoria episódica; la especificación no define ningún criterio para ello.

Veredicto del propio informe de simulación: la hipótesis principal no se confirmó en su forma fuerte. Se lograron la exactitud y el «menos visitas»; el crecimiento sublineal es débil, el coste de coordinación es desfavorable y no se cumplió el objetivo con presupuesto.

## 3. Comparación con COBWEB/CLASSIT y HNSW

Fuente: `docs/tr/NRA_Karsilastirma_Raporu.md`; cifras brutas `results/karsilastirma/sinama/ozet.json`; protocolo `karsilastirma/PROTOKOL.md`.

### 3.1 Protocolo

- **Referencias:** COBWEB/CLASSIT (jerarquía incremental de conceptos), HNSW (búsqueda aproximada de vecinos más cercanos) y su combinación (HNSW sobre los conceptos de COBWEB).
- **Validación:** ambas referencias se escribieron para este trabajo y se verificaron de antemano frente a bibliotecas existentes (COBWEB: árbol idéntico al de `concept_formation` 0.3.9 con `cutoff = 0`; HNSW: al nivel de faiss 1.16.0).
- **Semillas:** desarrollo 1000–1003; prueba 9000–9009, **primer y único uso**. Todas las decisiones se congelaron el 16 de noviembre de 2026 a las 16:50:12; después no se cambió ningún ajuste ni se repitió ningún resultado tras verlo.
- **No se ajustó ningún parámetro de NRA.**
- **Umbrales fijados de antemano:** exactitud ± 0,05; razón de coste 0,80 y 1,25; exponente de crecimiento ± 0,10.
- **Igualdad de condiciones:** los mismos encuentros en el mismo orden y la misma función de puntuación (cada jerarquía se convierte en un grafo de tipo NRA y se puntúa con la evidencia de NRA). Dos lecturas: **K1** mismo número de conceptos, **K2** misma memoria.

### 3.2 Veredicto sobre el aprendizaje [D-04, D-05]

Media ± desviación típica de 10 semillas de prueba; exactitud estricta.

| Mundo | NRA | COBWEB K1 (mismos conceptos) | COBWEB K2 (misma memoria) | Referencia etiquetada (regla de mayoría) | Veredicto del protocolo |
|---|---|---|---|---|---|
| 100 categorías, 10 000 encuentros | **0,424 ± 0,045** (86 conceptos) | 0,543 ± 0,037 | 0,639 ± 0,031 (1678 conceptos) | 0,515 ± 0,036 | **NRA peor** |
| 1000 categorías, 40 000 encuentros | **0,069 ± 0,016** (122 conceptos) | 0,115 ± 0,023 | 0,063 ± 0,076 (557 conceptos) | 0,497 ± 0,018 | **igual** (véase la advertencia) |

**La etiqueta «igual» con 1000 categorías no demuestra equivalencia:**

- COBWEB con el ajuste K2 **se bloqueó en la raíz en 8 de 10 semillas**: entre 39 494 y 39 928 de los 40 000 encuentros se quedaron en la raíz y no se construyó ningún árbol.
- En la lectura K1, los 122 conceptos de NRA limitan la exactitud a 0,122 como máximo. COBWEB sigue por encima de NRA en 10 de 10 semillas (diferencia −0,046 [−0,053; −0,039]); como queda por debajo del umbral, recibe la etiqueta «igual».
- El otro árbol COBWEB congelado, con el mismo límite de memoria, da **0,562 ± 0,024** (no entra en el veredicto; con el mismo umbral, «NRA peor»).
- Un COBWEB ajustado específicamente para esta escala da 0,424 ± 0,136 con la misma memoria; no es igualdad de condiciones, porque NRA no se ajustó.
- El veredicto está marcado como «dependiente de la función de puntuación»: la clasificación propia de COBWEB da 0,116 ± 0,077.

![G3 Comparación de métodos](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g3_yontem_karsilastirma.png)

*G3: fuente `results/karsilastirma/sinama/ozet.json`; semillas de prueba 9000–9009 (rótulos en turco).*

### 3.3 Las cifras de exactitud dependen de la regla de asignación

Todas las exactitudes se midieron con una regla de mayoría que asigna un concepto a **la categoría más frecuente entre los encuentros registrados en su subred**. Esta regla influye mucho en las cifras:

- La referencia que conoce las etiquetas obtiene, con los mismos datos, **0,659 con asignación por identidad** pero **0,515 con regla de mayoría** (100 categorías); con 1000 categorías, 0,658 frente a 0,497.
- El 28 % (100 categorías) y el 31 % (1000 categorías) de las sondas proceden de categorías que nunca aparecen en el flujo; con esta regla no pueden contarse como acierto en ningún grafo aprendido. Por eso el techo de exactitud es 0,721 y 0,694.
- La regla premia a los métodos que mantienen muchos nodos pequeños: la alta exactitud de COBWEB en K2 cuesta 1678 conceptos y una tasa de duplicados de 0,96; en NRA, esa tasa es 0,43.
- Una cifra como «NRA acierta el 42 %» no debería citarse nunca sin indicar la regla.

Con 100 categorías, NRA queda 0,119 por debajo de COBWEB con el mismo número de conceptos; **al menos 0,119** de la baja exactitud se debe al método.

### 3.4 Veredicto sobre el coste de búsqueda [D-06]

10 000 conceptos, punto de 0,95 de Recall@1:

| Variante | Cálculos de puntuación / consulta | Razón frente a HNSW (334) [IC 95 %] | Veredicto |
|---|---|---|---|
| NRA-Ü (diseño actual) | 2765 | 8,28 [7,92; 8,65] | **NRA peor** |
| NRA-D (rama experimental) | 403 | 1,21 [1,16; 1,26] | Igual en cálculos de puntuación; NRA mejor en apertura de nodos (0,27). **Depende de la unidad** |

- Exponente de crecimiento (cálculos de puntuación, de 100 a 10 000 conceptos): NRA-Ü 0,93, NRA-D 0,57, HNSW 0,33. Las dos variantes de NRA crecen más deprisa que HNSW.
- Memoria de índice por concepto: NRA-Ü 68, NRA-D 1112, HNSW 50 números; NRA-D necesita unas 22 veces más memoria de índice para alcanzar a HNSW.
- El resultado de NRA-D en apertura de nodos depende de cómo se cuente HNSW; con el segundo ajuste de HNSW, la razón es 3,97 (NRA peor).
- **Régimen exacto:** NRA garantiza el mismo resultado que la búsqueda exhaustiva; HNSW es aproximado. Respecto al punto de 0,99 de HNSW, el coste del régimen exacto es: NRA-Ü 2,66 (peor), NRA-D 0,56 (mejor). La garantía en sí no entró en el veredicto numérico.

**Combinación (COBWEB + HNSW):** con 100 categorías hay un compromiso (NRA es 0,221 / 0,217 menos exacto, pero usa 0,25 / 0,21 de los cálculos de puntuación); con 1000 categorías el veredicto formal es «NRA mejor», pero la exactitud de ambos lados es muy baja (0,065 y 0,063) y el árbol de la combinación está bloqueado en la raíz en 8 de 10 semillas.

**Conclusión del informe:** NRA no superó a los métodos existentes en exactitud, ni tampoco en coste de búsqueda con grandes conjuntos de conceptos. NRA destaca en la garantía del régimen exacto, en el coste por consulta en torno a un centenar de conceptos y en tener muchos menos conceptos, y menos duplicados, que COBWEB con la misma memoria. Las capacidades propias de NRA (asociación, memoria episódica, funcionamiento distribuido) no se midieron en esta comparación.

## 4. Extensiones v0.2 (P1–P6)

**Cómo se midió:** 48 objetos sintéticos + 12 objetos nuevos no enseñados; las imágenes pasaron por el ojo ResNet-50 y los objetos son formas generadas, no reales. El conjunto de prueba procede de un catálogo aparte y se usó **una sola vez**. Solo se mide NRA (sin memoria de ejemplos). Una ejecución, un único orden de flujo.

| Medida | 0.1.0 | 0.2 (ajuste del montaje) |
|---|---|---|
| **Enseñanza con nombre:** exactitud de prueba | 0,333 | **0,875** |
| Con nombre: proporción «un concepto por objeto» | 0,333 | 1,000 |
| Con nombre: «lo reconozco» erróneo ante objeto nuevo | 0,889 | 0,861 |
| **Enseñanza sin nombre:** exactitud de prueba | 0,333 | **0,281** |
| Sin nombre: «lo reconozco» erróneo ante objeto nuevo | 0,889 | 0,944 |
| Tiempo por observación, medio / máximo (con nombre) | 3 ms / 38 ms | 18 ms / 155 ms |

En el conjunto de desarrollo: con nombre 0,276 → 0,885; sin nombre 0,276 → 0,234.

![G4 Comparación de versiones](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g4_surum_karsilastirma.png)

*G4: fuente `iyilestirme_onerisi/olc_sinama.json`; una ejecución; la 0.1.0 no puede usar el nombre, así que su valor en la columna «con nombre» coincide con el de «sin nombre» (rótulos en turco).*

**Cómo leerlo:** la mayor parte del salto de 0,33 a 0,88 se debe a que se usa una información que la 0.1.0 no podía usar (el nombre). **No** es «aprender mejor en las mismas condiciones»; en las mismas condiciones (sin nombre), la 0.2 es algo peor. El rechazo de objetos no enseñados es débil en ambas versiones.

| Punto | Qué es | Resultado | En el montaje |
|---|---|---|---|
| P2 | Nombre = señal de «la misma cosa» | Superado (proporción de un concepto 1,00) | activado |
| P3 | Concepto provisional rápido | Superado (secuencia del teléfono: primer reconocimiento en el 5.º aprendizaje) | activado |
| P4 | Cola de candidatos | Parcial | activado |
| P6 | Prior de fondo fuerte | Parcial: el teléfono lo superó; se rebasó el criterio de reconocimiento erróneo de objetos nuevos (0,861) | activado |
| P1 | Evidencia de ejemplos dentro del concepto | No superado; perjudica sin nombre | desactivado |
| P5(a), P5(b) | Ponderación de dimensiones, anchura de entrada | No superado | desactivado |

**Secuencia del teléfono** (datos de desarrollo, una sola grabación) [D-13]: reconocidos tras el aprendizaje 7/24 (0.1.0) → 20/24 (0.2 sin nombre) → 24/24 (0.2 con nombre).

**Cola de candidatos (P4), mundo sintético** [D-12], solo semillas de desarrollo: 100 categorías, exactitud 0,454 → 0,518 (semilla 1000) y 0,406 → 0,480 (semilla 1001); 1000 categorías (una sola semilla), proporción inexplicada 0,613 → 0,057, conceptos 94 → 259, exactitud 0,055 → 0,178, duración 141 s → 806 s. No se ha confirmado con semillas de prueba; en la prueba de imágenes sin nombre no hay ganancia (0,333 → 0,333).

**¿Por qué está desactivada la regla de concordancia?** [D-14] Si se activara `NRA_AGREEMENT_UPGRADE`, un «no estoy seguro» pasaría a «lo reconozco» cuando la memoria de ejemplos y NRA dieran el mismo nombre. Los reconocimientos correctos subirían de 0,531 a 0,870, pero los «lo reconozco» erróneos ante objetos nuevos pasarían de **0,028 a 0,472**, unas 17 veces más. Por eso la regla se entregó desactivada.

## 5. Pruebas con cámara real

Todas son **sesiones únicas de un solo usuario**. Indican una tendencia, pero no permiten concluir. Las imágenes de cámara y los registros de experimentos son datos personales y no están en el repositorio.

### 5.1 Primer experimento con 12 objetos (modo experimento, 22 de noviembre de 2026) [D-11]

Ojo real (8766), ajuste 0.2, enseñanza con nombre; 12 objetos enseñados, 72 aprendizajes; 47 preguntas en la prueba (35 sobre objetos enseñados y 12 sobre 6 objetos no enseñados).

| | NRA | Memoria de ejemplos |
|---|---|---|
| Objetos enseñados, 35 preguntas: reconocidos correctamente | **32** | 30 |
| Objetos enseñados: «lo reconozco» erróneo | 3 | 2 |
| Objetos enseñados: no está seguro | 0 | 3 |
| Objetos no enseñados, 12 preguntas: «lo reconozco» erróneo | **6** | 4 |
| Objetos no enseñados: no está seguro | 0 | 3 |
| Objetos no enseñados: «no lo reconozco» (comportamiento correcto) | 6 | 5 |

![G5 Experimento con cámara real](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g5_gercek_kamera.png)

*G5: una sola sesión; sospecha de al menos un error de colocación; baja potencia estadística (rótulos en turco).*

**Advertencias:** una sesión, pocas preguntas; el usuario indicó que la agrupación fue errónea. Interpretación: con los objetos enseñados, NRA va a la par con la memoria de ejemplos; al rechazar objetos no enseñados es más débil.

### 5.2 Otras observaciones con cámara real

| Observación | Cifra | Montaje |
|---|---|---|
| Primera prueba en directo: se aprendieron una botella y una taza; el bolígrafo no llegó a ser un concepto fiable | sin cifra | 0.2 |
| Ante un objeto parecido no enseñado (botella de plástico), la memoria de ejemplos se equivocó y NRA lo rechazó | sin cifra; solo nota de sesión, la única observación que contradice D-11 [D-15] | 0.2 |
| Sesión mostrando solo la mano: 7 de 24 reconocidas; 19 tras enseñar además un bolígrafo | 7/24 → 19/24 | 8765, 0.1.0 |
| Aprendizaje autónomo: el mismo bolígrafo aprendido 32 veces, nacieron dos conceptos, 12 reconocidas | 12/32 | 8765 |
| La zona azul cubrió entre el 29 y el 60 % de la imagen; ningún concepto en 26 presentaciones | 0 conceptos | 8765 |
| Enmascarar la superficie mejoró el reconocimiento del bolígrafo entre sesiones | 18–20 % → 42–48 % | Ojo real, a partir de miniaturas; solo el bolígrafo azul es real, los demás son copias recoloreadas de la misma imagen; la máscara no se incorporó al montaje |

Con 2632 presentaciones generadas a partir de 47 imágenes de ejemplo locales (fotos y texturas, **no** imágenes de cámara), el ojo de ocho números alcanzó entre el 84 y el 89 % en presentaciones nuevas de objetos enseñados y el ojo real entre el 98 y el 99 %; «no lo reconozco» ante objetos nunca enseñados: 59–81 % frente a 78 %.

## 6. ¿En qué punto está cada afirmación?

| Afirmación | Estado |
|---|---|
| La búsqueda exacta da el mismo resultado que la exhaustiva | Respaldada (en el rango probado) |
| La búsqueda exacta visita menos nodos que la exhaustiva | Respaldada (6–9 %) |
| Las visitas crecen de forma sublineal | Débil (exponente 0,94) |
| El coste de los mensajes de control es aceptable | No respaldada (exponente 1,13) |
| La búsqueda con presupuesto logra el 95 % más barato | No respaldada en la rama de producción |
| El aprendizaje incremental forma conceptos con sentido | Débil |
| Aprende o busca mejor que los métodos existentes | **No respaldada** |
| Funciona bien enseñando con nombre (0.2) | Respaldada por una sola ejecución |
| Rechaza lo desconocido | No respaldada |
| La asociación y la memoria episódica son útiles | No medida |
| Funciona de forma distribuida | No medida |

## 7. Estado y limitaciones

**Madurez: TRL 3** (prueba analítica y experimental del concepto). Las funciones críticas cuentan con evidencia analítica y experimental (simulación, comparación); los componentes funcionan juntos en laboratorio, pero no se han validado en un entorno pertinente. El montaje con cámara se acerca al TRL 4 para una sola función estrecha. Objetivo propuesto a doce meses: TRL 5 en un ámbito de aplicación elegido. Veredicto de la evaluación de dirección: NRA no es hoy un candidato a producto, sino una arquitectura de investigación bien documentada que merece una inversión de validación limitada y con criterios fijados de antemano; para una inversión mayor falta evidencia comparativa.

Lo que funciona: enrutamiento correcto (6100/6100); quince invariantes comprobados antes de cada cambio estructural (cero cambios rechazados en las ejecuciones examinadas); reproducibilidad (semillas, determinismo); enseñanza con nombre (0,333 → 0,875, una ejecución); un núcleo independiente del sensor (paso de ocho rasgos a ResNet-50 sin cambiar el núcleo); ampliación compatible hacia atrás (con los indicadores 0.2 desactivados, las 95 pruebas de la 0.1.0 pasan sin cambios). Pruebas: 107 del núcleo y 9 del montaje con cámara.

| Limitación | Qué se midió |
|---|---|
| **Aprendizaje sin nombre débil** | Sintético: 0,40–0,42 con 100 categorías y 0,07 con 1000; prueba de imágenes sin nombre: 0,333 (0.1.0) y 0,281 (0.2) |
| **Sin superioridad frente a métodos consolidados** | 100 categorías: COBWEB 0,543/0,639, NRA 0,424; 10 000 conceptos: NRA 2765, HNSW 334 cálculos de puntuación |
| **Escalado abierto** | Exponente de visitas 0,94 (casi lineal); exponente de saltos 1,13 (por encima de lo lineal); objetivo con presupuesto no cumplido |
| **Rechazo de lo desconocido débil** | Sintético: «lo reconozco» erróneo 0,86–0,94; cámara real: 6 de 12 preguntas |
| **Conservación de lo antiguo no demostrada** | Exactitud flexible de las primeras categorías 0,74 → 0,52 |
| **Capacidades distintivas sin medir** | Utilidad de la asociación y la memoria episódica, funcionamiento distribuido, resistencia a la pérdida de mensajes |
| **Sin pruebas de campo** | La evidencia procede de simulaciones y del montaje de escritorio; cámara real: una sola sesión |
| **Sin revisión bibliográfica** | La valoración de originalidad se basa en conocimiento general |
| **No distribuido** | «Descentralizado» es la forma de decidir de la arquitectura; la simulación corre en un solo proceso y escribe en un solo archivo |
| **En la cámara no responde NRA** | En 8766, la respuesta principal procede de la memoria de ejemplos |

**Límite de independencia:** las extensiones 0.2 y sus mediciones fueron diseñadas, implementadas y medidas **por el mismo asistente y el mismo día** (22 de noviembre de 2026) que preparó el informe de evaluación de dirección [B-16]. Los criterios de aceptación se escribieron antes de las ejecuciones y el conjunto de prueba se usó una sola vez; aun así, no es una evaluación independiente. Además: los resultados de imágenes de la 0.2 son de una sola ejecución; los conjuntos de desarrollo y prueba proceden del mismo generador; la ganancia sintética de la cola de candidatos solo se midió con semillas de desarrollo; el resultado de cámara es una sola sesión con sospecha de error de colocación.

**Carencias técnicas:** archivos de estado en formato `pickle` (no cargar archivos no fiables); sin medición de cobertura ni pruebas de regresión de rendimiento; sin pruebas automáticas para el JavaScript de la página de la cámara; una copia completa del estado por cada cambio estructural (no escala); con el ajuste 0.2, el tiempo por observación pasó de 3 ms a 18 ms y la ejecución de mil categorías de 141 s a 806 s.

## 8. Preguntas abiertas

1. **¿Hay ganancia frente a referencias sencillas?** ¿Aporta esta estructura una ventaja medible frente a métodos sencillos construidos sobre un ojo congelado (por ejemplo, el vecino más cercano)?
2. **¿Puede mantenerse un escalado sublineal?** ¿Puede el coste de enrutamiento seguir siendo sublineal a medida que crece el número de conceptos?
3. **¿Puede el aprendizaje sin nombre llegar a ser utilizable?**

La evaluación de dirección añade dos preguntas: ¿aportan la asociación y la memoria episódica una utilidad medible, y puede corregirse el rechazo de lo desconocido?

## 9. Próximos pasos: una fase de validación con hitos

La evaluación no recomienda una inversión de producto, sino una **fase de validación científica de tres meses con hitos de decisión** (fase A), con criterios de éxito y de parada fijados de antemano.

| Paquete de trabajo | Criterio de éxito |
|---|---|
| A0. Control de versiones, copia de seguridad, pruebas con un solo comando | Repositorio y pruebas automáticas |
| A1. Confirmación independiente de los resultados 0.2 (semillas de prueba de reserva 9100–9109, prueba de imágenes con varias semillas) | Ganancia de la cola de candidatos por encima del umbral en 10 semillas de prueba |
| A2. Tarea y medida para la asociación y la memoria episódica; comparación con una referencia sencilla | Superar la referencia en al menos una medida fijada de antemano |
| A3. Rechazo de lo desconocido | Reducir el reconocimiento erróneo de extraños parecidos al nivel de la memoria de ejemplos |
| A4. Experimentos repetidos con cámara real | Al menos 5 sesiones; resultado con intervalo de confianza |
| A5. Revisión bibliográfica y posicionamiento | Valoración escrita de la originalidad |

- **Punto de decisión (mes 3):** ¿hay en A2 o A3 alguna ventaja frente a una referencia?
- **Criterio de parada:** si NRA no supera en ninguna tarea a una referencia sencilla (memoria de ejemplos, COBWEB o búsqueda vectorial), se abandona el objetivo de producto; el proyecto continúa como publicación académica o código de investigación abierto.

Fases siguientes y formas de contribuir: [Roadmap and Contributing](EN-Roadmap-and-Contributing) (en inglés). Reproducir los experimentos: [Reproducing Experiments](EN-Reproducing-Experiments) (en inglés).

## Véase también

- [Inicio](ES-Home) · [Arquitectura](ES-Architecture) · [NRA y redes neuronales](ES-NRA-vs-Neural-Networks) · [Primeros pasos](ES-Getting-Started)
- En inglés: [Results and Evaluation](EN-Results-and-Evaluation) · [Status and Limitations](EN-Status-and-Limitations) · [Specification and Invariants](EN-Specification-and-Invariants) · [FAQ](EN-FAQ)
