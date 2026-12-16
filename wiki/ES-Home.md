🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · **Español** · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# NRA – Neural Routing Architecture (wiki en español)

NRA (Neural Routing Architecture, «arquitectura de enrutamiento neuronal») es un prototipo de investigación que traslada al aprendizaje la lógica de enrutamiento descentralizada de las redes informáticas. Cada concepto es un nodo con identidad propia. Los nodos solo hablan con sus vecinos y publican resúmenes en forma de cotas superiores seguras (envolventes, *envelopes*). Una observación se encamina salto a salto hacia el concepto al que pertenece; si no existe ningún concepto adecuado, el sistema responde **«No reconozco esto»**. Esta wiki documenta los conceptos, el código, los experimentos y el estado actual del proyecto.

> **Estado:** prototipo de investigación (TRL 3). En las pruebas, el enrutamiento da el mismo resultado que una búsqueda exhaustiva. **No se ha demostrado** ninguna ventaja frente a los métodos consolidados. Detalles: [Resultados y limitaciones](ES-Results-and-Limitations).

## Ideas clave

- **Concepto = nodo.** Cada concepto aprendido es un nodo propio con un identificador fijo y sin significado. No existe ninguna tabla central de conceptos.
- **Solo hablan los vecinos.** Una consulta de reconocimiento no lleva dirección de destino; se encamina según su contenido.
- **Envolventes y cotas superiores seguras.** Cada nodo publica una cota de la puntuación más alta que podría alcanzar cualquier concepto situado por debajo. Si queda por debajo del umbral de reconocimiento, la rama no se abre, sin riesgo de pasar por alto el concepto correcto.
- **«No reconozco esto» forma parte del diseño.** Las observaciones desconocidas no se fuerzan a una clase; se acumulan como materia prima para conceptos nuevos.
- **Aprendizaje a dos velocidades.** Cada encuentro actualiza al instante contadores locales; los cambios estructurales (por ejemplo, el nacimiento de un concepto nuevo) se evalúan por separado. El sistema nunca se reentrena en su conjunto.

## ¿Por dónde empezar?

| Su objetivo | Lea |
|---|---|
| Entender la idea | [Fundamentos de redes](EN-Networking-Primer) (en inglés) → [Analogía cerebro-enrutamiento](EN-Brain-and-Routing-Analogy) (en inglés) → [Arquitectura](ES-Architecture) |
| Ver la diferencia con las redes neuronales | [NRA y redes neuronales](ES-NRA-vs-Neural-Networks) |
| Probarlo con una cámara | [Primeros pasos](ES-Getting-Started) |
| Valorar los resultados | [Resultados y limitaciones](ES-Results-and-Limitations) |
| Estudiar el código | [Code Guide](EN-Code-Guide) → [Specification and Invariants](EN-Specification-and-Invariants) (en inglés) |
| Contribuir | [Roadmap and Contributing](EN-Roadmap-and-Contributing) (en inglés) |

## NRA de un vistazo

![En una red, la dirección determina el destino; en la mente, lo determina el contenido](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.es.png)

*En una red, la dirección determina el destino; en la mente, lo determina el contenido (rótulos de la figura en turco).*

| Red informática | NRA |
|---|---|
| Enrutador | Nodo de concepto |
| Resumen de rutas | Envolvente (cota superior segura) |
| LSA de OSPF | Anuncio del resumen al padre |
| TTL | Límite de profundidad |
| ICMP «destino inalcanzable» | «No reconozco esto» |
| `traceroute` | Traza de la decisión |

## Balance honesto

| Tema | Estado |
|---|---|
| Madurez | Prototipo de investigación, **TRL 3**; no es un producto |
| Corrección del enrutamiento | En **las 6100 consultas probadas**, el mismo resultado de reconocimiento que la búsqueda exhaustiva |
| Coste en visitas | En un grafo preconstruido de 10 000 conceptos, **642** nodos visitados de media por consulta (6,4 % de la búsqueda exhaustiva); **131** en la rama experimental con resumen más ajustado |
| Aprendizaje con nombre | En la prueba sintética, la exactitud sube del **33 % al 88 %** (una sola ejecución) |
| Aprendizaje sin nombre | Débil: en torno al **40 %** con 100 categorías y al **7 %** con 1000 categorías |
| Comparación con COBWEB/HNSW | **No se ha demostrado** que NRA sea mejor que estos métodos consolidados |
| Escalado | Pregunta abierta: el número de visitas crece casi linealmente con el número de conceptos; el crecimiento sublineal buscado aún no se ha logrado en la versión principal |

## Páginas en español

1. [Arquitectura](ES-Architecture): nodos, envolventes, reconocimiento, aprendizaje a dos velocidades, conceptos candidatos
2. [NRA y redes neuronales](ES-NRA-vs-Neural-Networks): dónde reside el conocimiento, cómo se aprende, trazabilidad; el «ojo» ResNet-50
3. [Primeros pasos](ES-Getting-Started): instalación, pruebas, montaje con cámara, primer aprendizaje
4. [Resultados y limitaciones](ES-Results-and-Limitations): resultados medidos, comparaciones, limitaciones, preguntas abiertas

## Otras páginas (en inglés)

[Networking Primer](EN-Networking-Primer) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Use Cases](EN-Use-Cases) · [Installation and Testing](EN-Installation-and-Testing) · [Webcam Demo Guide](EN-Webcam-Demo-Guide) · [Code Guide](EN-Code-Guide) · [Reproducing Experiments](EN-Reproducing-Experiments) · [Specification and Invariants](EN-Specification-and-Invariants) · [Results and Evaluation](EN-Results-and-Evaluation) · [Status and Limitations](EN-Status-and-Limitations) · [Roadmap and Contributing](EN-Roadmap-and-Contributing) · [Glossary](EN-Glossary) · [FAQ](EN-FAQ) · [References](EN-References)

La versión de referencia, y la más completa, es la [wiki en turco](TR-Ana-Sayfa).

## Artículo

Las páginas conceptuales de esta wiki proceden del [artículo publicado en Celsus Hub](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c) (en turco): *«Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)»* (Aprender con la lógica de enrutamiento de las redes informáticas: Neural Routing Architecture).

## Licencia

El código se publica bajo la licencia [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE) y la documentación bajo [CC BY-NC-SA 4.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE-docs). No se permite el uso comercial.
