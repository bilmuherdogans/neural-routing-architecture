🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · **Español** · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# NRA y redes neuronales artificiales

Esta página explica, con tablas comparativas, en qué se diferencia NRA de las redes neuronales artificiales (RNA) clásicas y de los grandes modelos de lenguaje (LLM): dónde reside el conocimiento, cómo se aprende, cómo se añade un concepto nuevo, qué ocurre ante lo desconocido y si una decisión puede rastrearse. El contenido se basa en las secciones 5 y 8 del artículo. Esta comparación **no responde a la pregunta «¿cuál es mejor?»**: los logros de las redes neuronales son evidentes; NRA es un prototipo en fase de investigación que aborda otra pregunta por otro camino.

> **Que el nombre no engañe:** aunque lleve la palabra «neural», NRA no es una red neuronal artificial. La diferencia aparece en las preguntas de **dónde está el conocimiento** y **cómo cambia**.

La versión de referencia es la página en turco [TR-NRA-ve-Yapay-Sinir-Aglari](TR-NRA-ve-Yapay-Sinir-Aglari).

---

![Figura 7. En una red neuronal, el conocimiento se reparte entre los pesos; en NRA, cada concepto es un nodo independiente.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-07-ann-vs-nra.es.png)

*Figura 7. En una red neuronal, el conocimiento se reparte entre los pesos; en NRA, cada concepto es un nodo independiente (rótulos en turco).*

## 1. Cuatro analogías

### 1.1 La sopa y la biblioteca: ¿dónde está el conocimiento?

| Red neuronal: la sopa | NRA: la biblioteca |
|---|---|
| El conocimiento es como la sal de la sopa: se nota en cada cucharada, pero no se puede señalar ni volver a sacar | Cada concepto es un libro distinto en la estantería y tiene un identificador |
| El conocimiento «coche» está repartido entre millones de pesos | Para colocar un libro nuevo no hace falta reescribir los demás |

### 1.2 La escultura y la ciudad: ¿cómo se añade algo nuevo?

| Red neuronal clásica: la escultura | NRA: la ciudad |
|---|---|
| Se entrena con un gran conjunto de datos y **retropropagación** durante muchas pasadas, y luego el entrenamiento se da por terminado | Crece como una ciudad: se construye un barrio nuevo y se pone un cartel en su entrada |
| Para añadir una figura nueva, lo habitual es tener que **volver a esculpir** la obra | Las calles antiguas siguen en su sitio |
| De lo contrario, la red puede **olvidar** parte de lo aprendido [7] | Cuando se añade una red nueva a Internet, Internet no se reinicia; solo se anuncia la nueva ruta |

**Retropropagación:** el error se lleva desde la salida hacia la entrada y todos los pesos se corrigen poco a poco. El fenómeno por el que un aprendizaje nuevo deteriora el anterior se conoce en la literatura como «olvido catastrófico / interferencia catastrófica» (McCloskey y Cohen, 1989; véase [References](EN-References), en inglés).

### 1.3 El examen tipo test y «dirección no encontrada»: ante lo desconocido

| Clasificador estándar | NRA |
|---|---|
| Se parece a un alumno en un examen tipo test: incluso ante un objeto que nunca ha visto, **marca una de las opciones** | La respuesta **«No reconozco esto»** forma parte del diseño; equivale al mensaje de red **«destino inalcanzable»** |

Saber decir que no se sabe es también el primer paso para aprender un concepto nuevo: en NRA, las observaciones no reconocidas se acumulan en la reserva de la que nacen los conceptos candidatos (véase [Arquitectura](ES-Architecture)).

### 1.4 La caja negra y traceroute: ¿puede rastrearse la decisión?

| Red neuronal: caja negra | NRA: traceroute |
|---|---|
| Es difícil explicar **por qué** se dio una respuesta concreta | Por qué nodos pasó una consulta, por qué no se abrió cada rama y cuál fue el rival más cercano del concepto ganador **queda registrado** |

Es como seguir el recorrido de un pensamiento con el comando `traceroute` (véase [Networking Primer](EN-Networking-Primer), en inglés).

## 2. Comparación resumida: RNA clásica y NRA

| | Red neuronal artificial clásica | NRA |
|---|---|---|
| **¿Dónde está el conocimiento?** | Repartido entre todos los pesos | Cada concepto en un nodo propio |
| **¿Cómo aprende?** | Con muchos datos, retropropagación y entrenamiento por lotes | En cada encuentro, actualizando contadores locales |
| **Concepto nuevo** | Normalmente, reentrenamiento | Nodo nuevo; los antiguos no cambian |
| **Lo que no conoce** | Aun así elige una clase | Puede decir «No reconozco esto» |
| **Trazabilidad** | Difícil | El camino de la consulta se ve paso a paso |
| **Madurez** | Décadas de éxito demostrado | Prototipo en fase de investigación |

> **La última fila es importante.** Esta comparación no responde a la pregunta «¿cuál es mejor?». Los logros actuales de las redes neuronales son evidentes. NRA aborda otra pregunta por otro camino, y el valor de este enfoque **debe demostrarse con experimentos**.

## 3. Entrenamiento y aprendizaje: RNA, LLM y NRA

### 3.1 ¿Cómo se entrena una red neuronal?

1. Se reúnen miles, a menudo millones, de ejemplos.
2. La red genera una predicción para cada ejemplo.
3. Se calcula el error y, mediante retropropagación, se corrigen ligeramente **todos los pesos**.
4. El proceso se repite **recorriendo el conjunto de datos muchas veces**.
5. Al terminar el entrenamiento, los pesos se **congelan** y el modelo se pone en servicio.
6. Para añadir una clase nueva suele hacer falta **reentrenar** el modelo o hacer un **ajuste fino** (*fine-tuning*: seguir entrenando brevemente la red ya entrenada con datos nuevos).

### 3.2 Grandes modelos de lenguaje (LLM)

- Los LLM (Large Language Models) son el mismo método aplicado **a escala muy grande**: miles de millones de pesos, texto a escala de Internet y un entrenamiento de semanas en centros de datos.
- La tarea que aprende el modelo es **«predecir el siguiente fragmento de palabra»**; el lenguaje, el conocimiento y el razonamiento surgen como subproducto de esa tarea.
- Tras el entrenamiento, los pesos **no cambian** durante el uso; lo que se le dice al modelo en una conversación queda limitado a esa conversación.

### 3.3 El aprendizaje en NRA

- En cada encuentro solo se actualizan **los contadores del nodo implicado** (recuento, suma, suma de cuadrados). No hay pesos entrenados por retropropagación.
- Un concepto nuevo se añade como nodo nuevo; los nodos antiguos no se tocan.
- Aprender y usar ocurren a la vez: el sistema aprende mientras funciona.

Detalles: [Arquitectura](ES-Architecture) (aprendizaje a dos velocidades) y, más abajo, [Qué guarda un nodo](#qué-guarda-un-nodo).

### 3.4 Comparación a tres bandas

| | Entrenamiento de una red neuronal | Entrenamiento de un LLM | Aprendizaje en NRA |
|---|---|---|---|
| **¿Qué cambia?** | Todos los pesos | Miles de millones de pesos | Solo los contadores del nodo implicado |
| **¿Cuántos datos?** | Entrenando desde cero, cientos o miles de ejemplos por clase | Texto a escala de Internet | En el primer intento, unas pocas presentaciones por concepto (diciendo su nombre); **aún no se ha medido de forma sistemática** |
| **¿Cuándo aprende?** | Antes del uso, en una fase de entrenamiento aparte | Antes del uso | Durante el uso, en cada encuentro |
| **Hardware** | Normalmente una tarjeta gráfica | Un centro de datos | Un ordenador corriente |
| **Añadir algo nuevo** | Reentrenamiento o ajuste fino | Reentrenamiento, ajuste fino o aportar documentos externos | Un nodo nuevo; los antiguos no se tocan |
| **Qué sabe hacer** | Clasificar, detectar, predecir | Generar lenguaje, razonar, escribir código | Aprender y reconocer conceptos |

## 4. Propiedades que una red neuronal clásica no trae de serie

| Propiedad | En NRA | En una red neuronal clásica |
|---|---|---|
| **Identidad de un concepto** | El conocimiento «taza» puede mostrarse directamente, examinarse su contenido y leerse cuántas veces se ha visto | En la última capa hay pesos de la clase taza, pero lo que hace que una taza sea una taza está repartido por todas las capas anteriores |
| **Borrar o corregir un solo concepto** | Para un concepto mal aprendido basta con retirar su nodo; los demás conceptos no se ven afectados | Hacer «olvidar» una sola clase es un tema de investigación en sí mismo |
| **Saber cuánta evidencia hay** | Cada nodo sabe en cuántas observaciones se basa; un concepto visto dos veces no responde con la misma seguridad que uno visto doscientas | — |
| **«No reconozco esto» como parte del diseño** | Si no hay coincidencia, la observación no se fuerza a una clase | Se elige una clase de todos modos |
| **Entrenamiento y uso no separados** | El sistema aprende mientras funciona; no hay paso de reentrenar y volver a cargar | Entrenamiento y uso son fases separadas |
| **Rastro de la decisión** | Queda registrado por qué nodos pasó la consulta y por qué no se abrió cada rama | Caja negra |

## 5. Métodos afines en el campo de las redes neuronales

En el campo de las redes neuronales también hay métodos que buscan cubrir estas carencias:

| Método | Carencia que aborda |
|---|---|
| Aprendizaje basado en ejemplos | Representar un concepto explícitamente mediante ejemplos |
| Aprendizaje con pocos ejemplos (*few-shot*) | Aprender una clase nueva con pocos datos |
| Reconocimiento de conjunto abierto (*open-set*) | Distinguir lo desconocido como «desconocido» |
| Aprendizaje continuo (*continual learning*) | Aprender lo nuevo sin olvidar lo antiguo |

> **La diferencia de NRA** es que trata estas propiedades no como soluciones añadidas a posteriori, sino como **reglas básicas de la arquitectura**. Aún no se ha demostrado que esta diferencia aporte una ganancia medible; la comparación directa con métodos sencillos construidos sobre un ojo congelado (por ejemplo, el vecino más cercano) figura en la lista de «próximos pasos» del artículo. Véase [Resultados y limitaciones](ES-Results-and-Limitations).

## 6. NRA no sustituye a un LLM

> **Puntos importantes**
>
> - NRA **no** es un sistema pensado para sustituir a un LLM. No construye frases, no responde preguntas ni resume textos.
> - Cumple una tarea mucho más estrecha: **forma conceptos a partir de lo que ve** e indica a qué concepto pertenece una observación posterior, o que **no pertenece a ninguno**.
> - Un LLM obtiene su fuerza de cantidades enormes de datos. La pregunta de NRA es justo la contraria: **¿cuánto puede aprenderse mientras el sistema funciona, sin grandes datos ni una fase de entrenamiento aparte?**
> - No se ha demostrado que NRA sea mejor que los métodos consolidados.

## 7. En el montaje de NRA también hay una red neuronal

El montaje con cámara de NRA usa una red neuronal preentrenada y congelada (ResNet-50) para convertir la imagen en números. No es una contradicción: **ResNet percibe; NRA aprende y reconoce.**

![Figura 8. ResNet percibe; NRA aprende y reconoce.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-08-resnet.es.png)

*Figura 8. ResNet percibe; NRA aprende y reconoce (rótulos en turco).*

| Tarjeta de red | ResNet (el ojo) |
|---|---|
| Recibe la señal eléctrica del cable y la convierte en bits | Recibe la imagen de la cámara y la convierte en 2048 números (el montaje los reduce a 64) |
| **No decide** adónde va el paquete | **No decide** a qué concepto pertenece la imagen |

El ResNet-50 utilizado es una red muy extendida de **50 capas**, preentrenada (en ImageNet, según el comentario del código). Sus pesos están **congelados** y se le ha **quitado** la última capa de clasificación: nunca dice «esto es una taza» ni aprende de los objetos que se le muestran. Cadena de procesamiento según `apps/webcam-demo/eye.py`: el recorte del objeto se lleva a **224×224** → ResNet-50 produce **2048 números** → se normalizan a longitud unidad → una **proyección fija** (primeras componentes principales de los pesos del clasificador; 64×2048) los reduce a **64 números** → se estandarizan con un centro y una escala fijos. A NRA solo le llegan esos 64 números; el paquete `nra` en sí no cambia. Según el comentario del código, la imagen no se escribe en disco ni sale del ordenador. La calibración de la proyección no se calculó con datos reales de cámara, sino con representaciones sustitutas generadas a partir de imágenes de ejemplo locales.

El ojo es intercambiable: la primera versión **no** tenía ResNet y entregaba **8 números** obtenidos con medidas sencillas (proporción de color, brillo, tamaño, densidad de bordes, etc.); la prueba actual con «ojo real» entrega **64**. La calidad del ojo influye **directamente** en el resultado: **lo que un ojo débil no sabe distinguir, NRA tampoco puede distinguirlo.**

## Qué guarda un nodo

Supongamos que se ha mostrado una taza a la cámara, se ha dicho su nombre y el sistema ha aprendido el concepto. **No se comparan imágenes.** «No hay tabla central» no significa «no se guarda nada», sino que no existe un registro central del tipo **«esta imagen = taza»**; igual que los enrutadores tienen memoria, pero no existe una lista de todo Internet guardada en un solo sitio.

![Figura 9. Lo que se aprende no es una imagen, sino un pequeño resumen que el nodo «taza» guarda dentro de sí.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-09-where-is-the-mug.es.png)

*Figura 9. Lo que se aprende no es una imagen, sino un pequeño resumen que el nodo «taza» guarda dentro de sí (rótulos en turco).*

| Lo que guarda el nodo | Para qué sirve | Campo en especificación / código |
|---|---|---|
| **Número de encuentros** | Cuántas veces se ha visto el concepto y qué fuerza tiene la evidencia | `count` ([`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py)) |
| **Suma y suma de cuadrados por rasgo** | De ellas salen la media y la dispersión: cómo suele verse la taza y cuánto varía su aspecto | `s1`, `s2` (`exclusive_stats`, `aggregate_stats`) |
| **Prior de nacimiento** | Conocimiento inicial supuesto al crearse el concepto | `birth_prior` ([`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py)) |
| **Envolvente** | Resumen anunciado al nodo padre; con él se hace el enrutamiento | `envelope` ([`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py)) |
| **Tabla de enrutamiento local** | Solo los resúmenes de sus propios hijos | `routing_table` ([`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py)) |
| **Contadores de enlaces** | Dos números por enlace: cuántas veces se intentó y cuántas funcionó | `LinkCounter` ([`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py)) |
| **Como máximo 64 observaciones de ejemplo** | Ejemplos guardados como números; se usan si el concepto tiene que dividirse o fusionarse | `active_sample`, `reservoir_quota = 64` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |
| **Como máximo 20 episodios** | Cuándo y en qué escena se vio el concepto por última vez | `episodes`, `episode_capacity = 20` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |

- En esta lista **no hay pesos entrenados por retropropagación**; todos los valores son **contadores y sumas**. Una observación nueva se suma a los contadores correspondientes.
- El nombre («kupa», taza) es una **etiqueta** añadida al identificador; el identificador es un número permanente y sin significado.
- Según la especificación, las estadísticas proceden de los contadores, no de la muestra; aunque se borre un ejemplo, las estadísticas no se alteran (§10.2). En el código los contadores son enteros (`n`, `s1`, `s2` por dimensión), así que el orden de sumas y restas no cambia el resultado.

Cuando se vuelve a mostrar la taza, el ojo genera una nueva serie de 64 números; según las envolventes, se encamina hasta el nodo «taza», que comprueba si encaja claramente mejor con su media y su dispersión que una imagen corriente sin concepto. Si es así, la respuesta es **«kupa»**; si no, **«No reconozco esto»**. El sistema **no memoriza una imagen concreta**, sino un resumen del aspecto habitual y de su variación; por eso reconoce la taza aunque se muestre desde un ángulo algo distinto.

**Persistencia:** mientras funciona, todos los nodos están en memoria RAM; tras cada presentación, toda la red se escribe en **un único archivo** (el artículo lo llama `durum.pkl`; el montaje con ResNet usa `goz_durum.pkl`). La escritura es atómica: primero en un archivo temporal y después se sustituye el archivo principal con `os.replace`, de modo que un corte de luz no daña la copia anterior. En una prueba de cierre forzado y reinicio, **conceptos, nombres y respuestas se mantuvieron exactamente iguales**. El archivo es pequeño porque no contiene imágenes: **88 KB** tras la primera presentación, **114 KB** tras 48 y **4–5 MB** tras 20 000 presentaciones sintéticas. El montaje funciona en un **ordenador corriente sin tarjeta gráfica**. Más información: [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) (en inglés).

> **«Descentralizado»** describe hoy **la arquitectura, no el hardware**: ningún nodo ve toda la red, pero todos se ejecutan como una simulación dentro de un programa en un solo ordenador y se escriben en un único archivo. La estructura se presta a repartirse en el futuro entre varias máquinas; eso **aún no se ha hecho**.

## Véase también

- [Inicio](ES-Home) · [Arquitectura](ES-Architecture) · [Primeros pasos](ES-Getting-Started) · [Resultados y limitaciones](ES-Results-and-Limitations)
- En inglés: [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Use Cases](EN-Use-Cases) · [Glossary](EN-Glossary) · [References](EN-References)
