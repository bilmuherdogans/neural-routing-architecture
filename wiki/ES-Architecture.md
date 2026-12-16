🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · **Español** · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Arquitectura: llevar la lógica de enrutamiento al aprendizaje

Esta página describe cómo funciona NRA (Neural Routing Architecture): el principio «concepto = nodo», el intercambio de mensajes solo entre vecinos, el enrutamiento por contenido, las envolventes y cotas superiores seguras, la poda (*pruning*) sin riesgo de perder el concepto correcto, el umbral de reconocimiento y la respuesta «No reconozco esto», y el aprendizaje a dos velocidades (actualización de estadísticas; nacimiento, prueba y consolidación de conceptos candidatos). Se basa en la sección 4 del artículo, en la especificación congelada (`docs/spec/nra-v0.1-specification.tr.md`, versión 0.1.0) y en el código del paquete `src/nra/`. NRA es un prototipo de investigación (TRL 3): la parte de enrutamiento funciona correctamente en las pruebas, pero no se ha demostrado que supere a los métodos consolidados.

La versión de referencia es la página en turco [TR-Mimari](TR-Mimari).

---

## 1. Visión general

En NRA:

- **Cada concepto se representa mediante un nodo.**
- Los nodos intercambian mensajes **solo con los vecinos a los que están conectados**.
- Una observación (por ejemplo, los rasgos numéricos de un objeto captado por la cámara) entra en la red y busca, **parada a parada** como un paquete, el concepto al que pertenece.
- Diferencia con un paquete de red: **el mensaje de reconocimiento no tiene dirección de destino; se encamina según su contenido.**

![Figura 6. Reconocimiento en NRA: no se abre una rama cuya cota superior queda por debajo del umbral de reconocimiento. Los valores son ilustrativos.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-06-recognition.es.png)

*Figura 6. Reconocimiento en NRA: no se abre una rama cuya cota superior queda por debajo del umbral de reconocimiento. Los valores son ilustrativos (rótulos en turco).*

La idea central es el **resumen**: cada nodo publica una **cota superior segura** de la puntuación más alta que los conceptos situados por debajo pueden dar a una observación. Si esa cota queda por debajo del umbral de reconocimiento, no se entra en la rama, porque es seguro que el concepto correcto no está allí. Así, la observación «coche rojo» ni siquiera pasa por la rama «fruta», y este descarte se hace **sin riesgo de perder el concepto correcto**.

El aprendizaje también es **local** y transcurre a **dos velocidades**: cada encuentro actualiza al instante las estadísticas de los nodos implicados; los cambios estructurales, como el nacimiento de un concepto nuevo, se realizan en una fase aparte. **En ningún momento se reentrena el sistema completo.**

## 2. Correspondencia red → NRA

(Para los conceptos de redes, véase [Networking Primer](EN-Networking-Primer), en inglés).

| En una red informática | En NRA | Equivalente en la especificación |
|---|---|---|
| Enrutador | Nodo (concepto, o nodo índice que solo enruta) | Nodos `CONCEPT`, `INDEX` (§3.1) |
| Tabla de enrutamiento | Tabla local acotada que solo contiene los hijos del nodo | `routing_table`, como máximo `index_capacity` entradas (§7.1) |
| Resumen de rutas («`10.20.0.0/16` está detrás de mí») | Envolvente: resumen que abarca todos los conceptos por debajo del nodo | `envelope` (§7.2) |
| Elección de la interfaz de salida por coincidencia del prefijo más largo | Elección de las ramas que se abren según la cota superior segura calculada a partir de la envolvente | Regla de poda (§7.4) |
| Actualización de enrutamiento (LSA de OSPF) | Un concepto modificado anuncia su resumen a sus padres | Mensaje `PROTOTYPE_UPDATE` (§6.3, §7.2) |
| TTL | Límite de profundidad de la consulta | Campo de cabecera `ttl`; disminuye en uno con cada `RECOGNIZE` (§6.2, §7.3) |
| ICMP «destino inalcanzable» | Respuesta «No reconozco esto» | Estado de consulta `NO_MATCH` (§6.4) |
| Anuncio de una red nueva | Nacimiento de un concepto nuevo | Nacimiento: reserva → candidato → periodo de prueba → activación (§9.2) |

Otras analogías presentes en la especificación y en el código:

| En la red | En NRA | Nota |
|---|---|---|
| Hello de OSPF | Mensaje `NEIGHBOR_HELLO` | Reservado; **no se usa** en la v0.1 sin pérdidas (§6.3) |
| Borrado de una entrada ARP/MAC sin uso | Retirada de un candidato que no supera la prueba | §9.2 |
| `traceroute` | `execution_path` en la salida, ramas no abiertas y rivales | §7.5 |
| Compartición de conceptos al estilo BGP, separación de sentidos al estilo VLAN, enlace con el lenguaje al estilo DNS | **Fuera del alcance** de la v0.1; quedan para versiones posteriores | §1.4 |

## 3. Principios fundamentales

Los seis principios de la especificación (§1.2):

| # | Principio | Significado |
|---|---|---|
| 1 | Identidad, significado y acceso están separados | La dirección de un concepto determina su identidad; los enlaces aprendidos determinan cómo llegar a él |
| 2 | El acceso es distribuido | Mensajes estructurados, cotas superiores seguras y tablas locales acotadas; **no hay una tabla central de conceptos** |
| 3 | El aprendizaje tiene dos velocidades | Los encuentros actualizan estadísticas locales; los cambios estructurales se ponen a prueba con evidencia independiente |
| 4 | La memoria es selectiva | Estadísticas, muestras de aprendizaje, evidencias protegidas y memoria episódica están separadas |
| 5 | El éxito se determina experimentalmente | Que NRA no supere a los métodos existentes también es un resultado válido |
| 6 | Tres relaciones están separadas | La relación semántica, la de enrutamiento y la pertenencia estadística no se cargan en el mismo enlace ni en el mismo contador |

## 4. Tipos de nodo e identidad

| Tipo | Función | ¿Concepto? | Identificador |
|---|---|---|---|
| `ENTRY` | Inicia y recoge la consulta (recolector); mantiene una tabla de entrada acotada | No | `ENTRY-n` |
| `BACKGROUND` | Mantiene la distribución de todos los encuentros (`p_0`) y el número total de escenas (`N`) | No | Ninguno |
| `CONCEPT` | Concepto aprendido; nodo de procesamiento activo | Sí | `CONCEPT_n` |
| `INDEX` | Solo enruta; lleva una envolvente de resumen | No | `INDEX_n` |
| `CANDIDATE` | Candidato en periodo de prueba; se evalúa en la sombra | Todavía no | `CONCEPT_n` (reservado) |

> **Regla:** todo concepto es un nodo, pero no todo nodo es un concepto. Un nodo `INDEX` solo enruta, no lleva nombre ni significado y nunca se devuelve como respuesta. `BACKGROUND` es una referencia estadística común, **no un directorio de conceptos**.

**Reglas de identidad:** el identificador es un número **plano, sin significado y permanente**, sin información de categoría ni de posición. Se asigna una sola vez y **nunca se reutiliza** (tampoco el de un candidato retirado ni el de un concepto fusionado). En una fusión, el identificador antiguo pervive como registro `MERGED_INTO`; las referencias a él se resuelven al nuevo. **El nombre no forma parte de la identidad:** en el montaje con cámara, el nombre que da el usuario (por ejemplo, «kupa», taza) es solo una etiqueta añadida al identificador. En resumen: *identidad* = número invariable, *posición* = lugar actual en la red, *significado* = distribución y relaciones aprendidas con el tiempo.

### Estado de un nodo `CONCEPT`

| Campo | Contenido |
|---|---|
| `concept_id`, `status` | Identificador; `ACTIVE` o `MERGED_INTO:<id>` |
| `birth_prior` | Prior adoptado al nacer e invariable después |
| `exclusive_stats` | Estadísticos suficientes de los encuentros que pertenecen directamente a este nodo |
| `aggregate_stats` | Estadísticos suficientes de este nodo y de todos sus descendientes únicos |
| `semantic_parents`, `semantic_children` | Enlaces de especialización entrantes y salientes |
| `association_out` | Enlaces de asociación salientes y sus contadores |
| `routing_table` | Entradas hijas (concepto o `INDEX`) con una copia de su envolvente |
| `envelope` | Envolvente de la subred publicada a los padres |
| `active_sample` | Muestra de reservorio de los encuentros del nodo (máximo 64 por defecto) |
| `scene_count`, `aggregate_scene_count` | Contadores de escenas (para el recuerdo) |
| `typical_evidence` | Nivel de evidencia típico |
| `episodes` | Registros de memoria episódica (máximo 20 por defecto) |

> **Las reglas del protocolo no residen en el nodo.** Todos los nodos ejecutan el mismo protocolo; lo que cambia de un nodo a otro es el estado. Para una descripción accesible de lo que guarda un nodo, véase [NRA y redes neuronales](ES-NRA-vs-Neural-Networks#qué-guarda-un-nodo).

## 5. Enlaces y contadores

| Tipo | Significado | Ciclos | ¿Se usa en el reconocimiento? |
|---|---|---|---|
| Especialización A → B | B es una forma más específica de A | Prohibidos | Sí |
| Asociación A → B | Cuando se ve A, B aparece en la misma escena | Permitidos | **No** (se usa en el recuerdo) |
| Índice P → X | Sin significado; enruta | Prohibidos | Sí |
| Atajo `ENTRY` → X | Sin significado; aporta pronto un buen candidato | No aplica | Sí |

- Los enlaces son **dirigidos**.
- Cada enlace lleva una probabilidad propia de su tipo como **dos contadores**: cuántas veces se intentó y cuántas funcionó. La proporción da la fuerza; el número de intentos, la confianza; se interpreta con un prior beta.
- La similitud no se guarda en el enlace; se calcula a partir de dos distribuciones.
- El grafo de reconocimiento (enlaces de especialización + índice) es un grafo **dirigido acíclico**.

## 6. Entrada: encuentro y vector de rasgos

- NRA **no procesa imágenes en bruto.** El sensor («ojo») está fuera de NRA y produce para cada encuentro un **vector de rasgos** de longitud fija. En el montaje con cámara, este vector tiene 64 números.
- **Encuentro:** observaciones de una misma entidad seguida sin interrupción; un único ejemplo de aprendizaje.
- **Escena:** contexto de los encuentros observados juntos.
- **Desconocido no es cero:** `known_mask` indica qué dimensiones se midieron; 0 significa «observado y ausente».
- Campos de un registro de encuentro: `observation_id`, `encounter_id`, `scene_id`; `timestamp`, `sensor_type` (`VISION` en v0.1), `schema_version`; `features`, `known_mask`.

## 7. Evidencia y umbral de reconocimiento

Cada concepto tiene una única **distribución predictiva** autosuficiente `p_c(x)`. En las dimensiones continuas se usa una t de Student basada en una Normal-Gamma-Inversa; en las binarias, una predictiva Beta-Bernoulli; las dimensiones se suponen condicionalmente independientes (supuesto explícito).

La **evidencia** mide cuánto mejor explica el concepto la observación que el fondo (razón de log-verosimilitud):

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : dimensiones conocidas en la observación
p_c : distribución predictiva canónica del concepto
p_0 : distribución de BACKGROUND en la instantánea de la consulta
```

Dicho de forma sencilla, el nodo responde a la pregunta: *«¿Encajan estos números claramente mejor con mi media y mi dispersión que una imagen corriente que no pertenece a ningún concepto?»*

| Propiedad | Explicación |
|---|---|
| Independencia del camino | La evidencia es la misma sea cual sea el camino por el que se llega al concepto |
| Umbral de reconocimiento `T_tanı` | La magnitud y la suficiencia de la evidencia son cosas distintas; el umbral se calibra experimentalmente y no se supone que cero baste. En el código `T_recog`, 6,0 nats por defecto |
| Instantánea | Una consulta se ejecuta sobre una única instantánea del grafo y los modelos; las actualizaciones se aplican al terminar la consulta |

## 8. Mensajes: solo con vecinos, enrutados por contenido

- Los mensajes son lógicos; en la v0.1 se procesan en una **cola de eventos**. La simulación es sin pérdidas y determinista.
- No se supone un canal gratuito e ilimitado: el camino de cada mensaje está definido y **su coste se contabiliza**. Cada retransmisión es un salto.
- `RECOGNIZE` **no tiene dirección de destino** (`destination_id` puede estar vacío); se enruta por contenido.

Campos de cabecera: `query_id`, `message_id`, `branch_id`, `message_type`, `source_id` (recolector), `destination_id` (puede ser `null` en el reconocimiento), `ttl`, `priority`, `schema_version`, `graph_version`, `payload`.

| Tipo (v0.1) | Sentido | Función |
|---|---|---|
| `RECOGNIZE` | Padre → hijo | Pide al nodo su propia evidencia y las cotas de sus hijos |
| `REPORT` | Nodo → recolector | Identificador, tipo, evidencia, padres semánticos, cotas superiores de las entradas hijas |
| `EXPAND` | Recolector → nodo | Hijos que se abrirán en el siguiente nivel |
| `ALREADY_VISITED` | Nodo → remitente | Respuesta breve a la segunda llegada de la misma consulta |
| `EVALUATE` | Recolector → ancestro | Pide la evidencia de un ancestro semántico aún no evaluado del mejor candidato |
| `CONFIRM` | Recolector → propietario y ancestros | Notifica la actualización de aprendizaje |
| `PROTOTYPE_UPDATE` | Nodo → padres | Publica la nueva envolvente (como una LSA de OSPF) |
| `NEIGHBOR_HELLO` | Entre vecinos | Reservado; no se usa en la v0.1 |
| `RECALL_ASSOCIATIONS`, `RECALL_EPISODES` | Desde un concepto | Recuerdo de asociaciones y episodios |

| Estado de la consulta | Significado |
|---|---|
| `COMPLETED` | Se abrieron todas las ramas no podadas |
| `PARTIAL_TTL` | Una rama no podada no pudo abrirse porque se agotó el TTL |
| `PARTIAL_BUDGET` | Una rama no podada no pudo abrirse porque se agotó el presupuesto |
| `NO_MATCH` | Se demostró mediante las cotas que ningún concepto puede superar el umbral («No reconozco esto») |

> Una búsqueda que termina por TTL o por presupuesto **no es una búsqueda satisfactoria.**

## 9. Envolvente y cota superior segura

Cada nodo publica una envolvente que **cubre, dimensión a dimensión**, los parámetros predictivos de todos los conceptos de su subred (una caja de parámetros en las dimensiones continuas, un intervalo de probabilidad en las binarias). Los parámetros procedentes de los priors de nacimiento también se incluyen.

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

Propiedad obligatoria:   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
(T_u: todos los conceptos de la subred de u)
```

| Regla | Explicación |
|---|---|
| La seguridad, primero | Se acepta una cota **holgada pero segura**; no se acepta una **ajustada pero insegura** |
| Atomicidad | Una actualización del modelo y el cambio de envolvente que exige se aplican en la misma versión; no se afirma exactitud con una envolvente desfasada |
| Anuncio | Cuando la envolvente se ensancha, el nodo envía `PROTOTYPE_UPDATE` a todos sus padres; estos mensajes cuentan en el coste |
| Límite de tabla | Ninguna tabla supera `index_capacity`; al superarla, las entradas se agrupan de forma que el ensanchamiento total de las envolventes sea mínimo y se cuelgan de nodos `INDEX` (al estilo de un árbol R; partición cuadrática de Guttman) |

> **¿Por qué «sin perder el concepto correcto»?** La cota superior es un valor que ningún concepto de la subred puede superar. Si está por debajo del umbral, ningún concepto de esa rama puede alcanzarlo; por tanto, no abrir la rama no cambia el resultado. Equivalente en redes: si el resumen de rutas no cubre el destino, el paquete no se envía en esa dirección.

## 10. Flujo de reconocimiento y poda

1. `ENTRY` recibe el encuentro y pide a `BACKGROUND` la instantánea (`log p_0(x_k)` para cada dimensión conocida, y `N`).
2. `ENTRY` abre una consulta y calcula la cota superior de cada entrada de su tabla de entrada; ese es el primer nivel. La mejor evidencia `S_best` empieza sin definir.
3. En cada nivel: el recolector aplica la regla de poda y el presupuesto; cada nodo que se abre recibe `RECOGNIZE` de su padre (el TTL disminuye en uno); si el nodo ya había recibido la consulta, responde `ALREADY_VISITED`; si no, y es un concepto, calcula su evidencia y la cota de cada entrada de su tabla y envía `REPORT`; cuando llegan todos los informes del nivel, el recolector actualiza `S_best` y comunica con `EXPAND` los hijos que se abrirán.
4. Cuando no quedan ramas por abrir, se selecciona el resultado.

**Regla de poda:**

```text
la rama u se poda  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : mayor evidencia de concepto calculada hasta ahora en toda la consulta
s_min  : margen de separación (protege a los rivales cercanos)
```

- La regla garantiza que **todo rival que pueda quedar a menos de `s_min` del ganador se evalúa por completo**. La salida no es la clasificación completa, sino **el mejor candidato y el conjunto de rivales cercanos**.
- Un `S_best` desfasado solo hace que se pode menos; no compromete la seguridad.

```mermaid
flowchart TD
    A["Ojo: imagen → vector de rasgos (64 números)"] --> B["ENTRY: se abre la consulta, se obtiene la instantánea de BACKGROUND"]
    B --> C["Para cada entrada de la tabla de entrada se calcula la cota superior U a partir de la envolvente"]
    C --> D{"¿U < max(T_tanı, S_best − s_min)?"}
    D -- "Sí" --> E["Rama podada: ningún concepto de esa subred puede superar el umbral"]
    D -- "No" --> F{"¿Queda TTL o presupuesto?"}
    F -- "No" --> G["Rama no abierta: consulta PARTIAL_TTL / PARTIAL_BUDGET"]
    F -- "Sí" --> H["RECOGNIZE: el nodo envía con REPORT su evidencia y las cotas de sus hijos"]
    H --> I["El recolector actualiza S_best y comunica con EXPAND los hijos que se abrirán"]
    I --> D
    E --> J{"¿Quedan ramas por abrir?"}
    I --> J
    J -- "No" --> K{"¿Mejor evidencia ≥ T_tanı?"}
    K -- "Sí" --> L["Resultado: concepto reconocido + rivales cercanos + camino seguido"]
    K -- "No" --> M["NO_MATCH: 'No reconozco esto'"]
    L --> N["Aprendizaje rápido: se actualizan los contadores del propietario y sus ancestros"]
    M --> O["La observación pasa a la reserva de ENTRY: fuente de conceptos candidatos"]
```

| Régimen de búsqueda | Condición | Resultado esperado |
|---|---|---|
| Exacto | Presupuesto ilimitado, envolventes seguras | El mismo mejor candidato que la búsqueda exhaustiva |
| Con presupuesto | Presupuesto limitado | Menor coste; puede fallar |

Un concepto solo puede pasarse por alto **en una búsqueda parcial**.

## 11. Selección del resultado y «No reconozco esto»

1. **Mejor candidato** (`best_evidence_concept`): el concepto con mayor evidencia.
2. **Evaluación de ancestros:** se pide con `EVALUATE` la evidencia de los ancestros semánticos aún no evaluados del mejor candidato.
3. **Ancestros cualificados:** aquellos cuya evidencia supera tanto `T_tanı` como `E(b, x) − δ_iniş`.
4. **Concepto informado** (`reported_concept`): el más general de los cualificados; si hay varios, se elige de forma determinista (primero la evidencia, luego el número de encuentros confirmados y luego el identificador menor).
5. **Rivales:** conceptos que no son ni ancestros ni descendientes del mejor candidato y cuya evidencia supera `max(T_tanı, E(b, x) − s_min)`.
6. **Propietario canónico:** el único nodo al que se imputa el encuentro.

Ejemplo de la especificación: con `E(A) = 5.00`, `E(B) = 5.06`, `δ_iniş = 0.20` y B hijo de A, el mejor candidato es B y el concepto informado es A.

La salida incluye `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `canonical_owner`, `evidence_score`, `rivals`, `execution_path`, `valid_semantic_paths`, `status`. Como queda registrado por qué nodos pasó la consulta y cuál fue el rival más cercano, la decisión puede seguirse como con `traceroute`.

> **«No reconozco esto» no es un error, sino parte del diseño.** `NO_MATCH` se devuelve cuando ningún concepto visitado supera `T_tanı` **y** la cota de cada rama no abierta queda por debajo de `T_tanı`. El sistema no fuerza la observación a una clase. Saber decir que no se sabe es también el primer paso para aprender un concepto nuevo: las observaciones no reconocidas se acumulan en la reserva de la que nacen los conceptos candidatos.

## 12. Aprendizaje a dos velocidades

| | Aprendizaje rápido | Consolidación estructural |
|---|---|---|
| Cuándo | En cada encuentro, al terminar la consulta | En un paso aparte, desencadenado por contadores |
| Qué cambia | Contadores y envolventes de los nodos implicados | Estructura del grafo: nacimiento, fusión, creación de `INDEX` y promoción |
| Medida | — | Ganancia media de log-predicción `G` por encuentro |
| Código | [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py), [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py), [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py), [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) |

### 12.1 Aprendizaje rápido: la regla de las tres zonas

| Zona | Condición | Actualización | Dónde se registra el encuentro |
|---|---|---|---|
| Fuerte | Estado `COMPLETED`, mejor evidencia por encima de `T_tanı`, sin rivales | Propietario canónico y todos sus ancestros semánticos | En la muestra del propietario |
| Incierta | Evidencia por encima de `T_tanı`, pero con rivales o búsqueda parcial | Propietario (ancestro común más específico de los rivales) y sus ancestros | En el propietario, marcado como «sin resolver» |
| Inexplicada | Estado `NO_MATCH` | Ningún concepto | En la reserva de `ENTRY` |

- **Recuento único:** cada encuentro tiene un único propietario canónico; en un grafo con varios padres, un descendiente alcanzado por caminos distintos se cuenta una sola vez.
- La actualización es una **actualización de contadores y sumas**: no hay retropropagación ni corrección de pesos.
- `BACKGROUND` se actualiza con cada encuentro.
- **Límite:** sin retroalimentación externa, ninguna regla puede detectar un reconocimiento seguro de sí mismo pero erróneo.

### 12.2 Consolidación estructural: una sola medida

```text
G = (1/N) Σ_t [ log p_separado(x_t) − log p_único(x_t) ]

G > δ_ayır                 → se prefiere la estructura separada
G < δ_birleş               → se prefiere la estructura fusionada
δ_birleş ≤ G ≤ δ_ayır      → se conserva la estructura actual
```

Reglas comunes: **separación de datos** (los datos que crean un candidato son distintos de los que lo ponen a prueba; la ganancia solo se mide en encuentros llegados **después** de crearlo); **evaluación en la sombra** (hasta su activación, el candidato no entra en el grafo de producción ni afecta a ninguna respuesta); **aplicación atómica** (un cambio estructural se aplica de una vez, como nueva versión del grafo, tras comprobar los invariantes); **periodo de espera** (tras una operación estructural, la operación inversa sobre los mismos nodos queda bloqueada durante un tiempo).

### 12.3 ¿Cómo nace un concepto nuevo?

En pocas palabras: cuando se acumulan observaciones parecidas pero no reconocidas, se forma un **concepto candidato**; se **pone a prueba** con observaciones nuevas y, si resulta útil, se convierte en un **nodo permanente**.

1. **Reserva.** Un encuentro que pertenece a un nodo se añade a su muestra. Los encuentros que ningún concepto explica van a la reserva de `ENTRY`.
2. **Candidato.** En la consolidación, la reserva se agrupa localmente. Un grupo con al menos `n_aday` encuentros procedentes de al menos dos escenas distintas se propone como `CANDIDATE`. Su prior de nacimiento es la distribución actual del nodo bajo el que nace.
3. **Periodo de prueba.** Se mide la ganancia de mezcla en los encuentros posteriores:
   ```text
   G = (1/N) Σ_t [ log( π · p_aday(x_t) + (1 − π) · p_kalan(x_t) ) − log p_A(x_t) ]
   ```
4. **Activación.** Si `N ≥ n_min` y `G > δ_ayır`, el candidato se activa como hijo en la siguiente versión del grafo; la propiedad de sus encuentros pasa a él.
5. **Retirada.** Si la ventana de prueba expira sin cumplirse la condición, su identificador se retira y sus encuentros vuelven a la reserva.

> **El primer concepto también nace así; no se crea a mano.** La división no es un mecanismo aparte: son varios nacimientos bajo el mismo nodo.

### 12.4 Otras operaciones estructurales

| Operación | Resumen |
|---|---|
| **Fusión** | Dos conceptos que siguen siendo rivales de forma persistente se fusionan si son equivalentes tanto en el canal de apariencia como en el de contexto; se conserva el identificador con más encuentros y el otro pasa a `MERGED_INTO` |
| **Creación de `INDEX`** | Cuando una tabla supera `index_capacity`, las entradas se agrupan; el objetivo son cotas ajustadas, no significado |
| **Promoción de `INDEX`** | Si sus miembros comparten una estructura común y predecible, el `INDEX` se promueve a concepto nuevo |

### 12.5 Nombres en el montaje con cámara

Según el artículo, en el modo en que el usuario enseña dando nombre al objeto, la exactitud en la prueba sintética sube del 33 % al 88 %; el aprendizaje sin nombre sigue siendo débil. Esta función procede de las extensiones 0.2 añadidas sobre la especificación 0.1.0 (véanse `docs/reports/v0.2-improvement-proposal.tr.md` y [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py); con los indicadores desactivados, el comportamiento es el de 0.1.0).

## 13. Invariantes

La especificación tiene 15 invariantes; cada uno corresponde a una prueba automática en la simulación ([`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py), `tests/test_invariants.py`). Los que definen más directamente la arquitectura:

| N.º | Invariante |
|---|---|
| INV-2 | El grafo de reconocimiento es dirigido y acíclico |
| INV-3 | Existe al menos un camino desde `ENTRY` hasta cada concepto activo |
| INV-4 | Ninguna tabla de enrutamiento supera `index_capacity` |
| INV-5 | En cada instantánea, `U_u(x) ≥ max E(c, x)` (seguridad de la envolvente) |
| INV-9 | En el régimen exacto, una rama podada no contiene ningún concepto a menos de `s_min` del mejor candidato; `NO_MATCH` solo se devuelve si se demuestra mediante las cotas |
| INV-10 | Un `CANDIDATE` no afecta al grafo de producción ni a la respuesta de reconocimiento |
| INV-13 | Ningún nodo mantiene un directorio de conceptos fuera de su tabla local acotada; el recolector solo guarda el estado de su propia consulta |

Lista completa: [Specification and Invariants](EN-Specification-and-Invariants) (en inglés).

## 14. Parámetros

Los valores por defecto están en la clase `Params` de `src/nra/config.py`. Se eligieron **solo en mundos de desarrollo** y se congelaron antes de las pruebas; el montaje con cámara modifica algunos.

| Parámetro (especificación / código) | Función | Por defecto |
|---|---|---|
| `T_tanı` / `T_recog` | Umbral de reconocimiento | 6,0 (nats) |
| `s_min` | Margen de separación: protección de rivales cercanos | 1,5 |
| `δ_iniş` / `delta_descend` | Nivel de especificidad informado | 1,0 |
| `δ_ayır` / `delta_split` | Umbral de aceptación de una nueva separación | 0,05 |
| `κ` / `kappa` | Peso en pseudocuentas del prior de nacimiento | 4,0 |
| `n_aday` / `n_candidate` | Mínimo de encuentros para proponer un candidato | 10 |
| `n_min` | Mínimo de encuentros de prueba para una decisión estructural | 30 |
| `TTL` / `ttl` | Profundidad de la consulta | 64 |
| `index_capacity` | Tamaño máximo de una tabla de enrutamiento | 8 |
| `reservoir_quota` | Muestra activa por nodo | 64 |
| `candidate_quota` | Candidatos evaluados a la vez | 8 |
| `episode_capacity` | Huecos de episodio por concepto | 20 |

## 15. Mapa del código (`src/nra/`)

| Módulo | Función | Especificación |
|---|---|---|
| [`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py) | Nodos (`ConceptNode`, `IndexNode`, `EntryNode`, `Background`), contadores de enlaces, estado; los nodos solo se referencian por identificador | §3–4 |
| [`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py) | Asignación y registro de identificadores (`MERGED_INTO`, `RETIRED`, `PROMOTED_TO`) | §3.2 |
| [`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py) | Esquema de rasgos y registro de encuentro | §2 |
| [`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py) | Estadísticos suficientes: recuento, suma, suma de cuadrados (contadores enteros) | §3.3, §8.2 |
| [`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py) | Modelo probabilístico y evidencia (t de Student, Beta-Bernoulli, prior de nacimiento) | §5 |
| [`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py) | Cabecera de mensajes y contadores de coste | §6 |
| [`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py) | Envolvente y cálculo de la cota superior segura | §7.2 |
| [`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py) | Tablas de enrutamiento, creación de `INDEX`, difusión de envolventes | §7.2, §8.4, §9.4 |
| [`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py) | Consulta de reconocimiento por mensajes (`run_query`, `recognize`) y búsqueda exhaustiva de comparación (`exhaustive`) | §6–7 |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py) | Selección del resultado y estados de consulta; la misma selección se aplica a la búsqueda exhaustiva | §7.5, §8.2 |
| [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | Aprendizaje rápido: regla de tres zonas, recuento único, actualización de contadores | §8 |
| [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py) | Nacimiento y división: reserva → candidato → periodo de prueba → activación/retirada | §9.2 |
| [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py) | Fusión | §9.3 |
| [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py) | Promoción de un `INDEX` a concepto | §9.5 |
| [`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py) | Utilidades comunes de los cambios estructurales | §8–9 |
| [`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py) | Muestra activa (reservorio), almacén de evidencias protegidas, memoria episódica | §10, §11.3 |
| [`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py) | Recuerdo de asociaciones y episodios | §11 |
| [`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) | Comprobación de invariantes | §12 |
| [`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) | Parámetros, reglas aprobadas, decisiones de implementación, indicadores 0.2 | §13, §17 |
| [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) | Sistema completo: reconocimiento + aprendizaje rápido + consolidación + recuerdo; los cambios estructurales se aplican en una copia preparada | — |
| [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) | Propuestas 0.2 (se activan con indicadores) | Borrador v0.2 |
| [`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py), [`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py), [`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py), [`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py), [`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) | Mundo sintético, banco de pruebas, experimentos, métricas y tablas de informe | §15 |

Guía detallada del código: [Code Guide](EN-Code-Guide) (en inglés).

## 16. Estado medido y límites

![Figura 10. Número medio de nodos visitados por consulta en la red preconstruida de 10 000 conceptos.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-10-visits.es.png)

*Figura 10. Número medio de nodos visitados por consulta en la red preconstruida de 10 000 conceptos (rótulos en turco).*

| Tema | Estado |
|---|---|
| Corrección del enrutamiento | En **las 6100 consultas probadas**, NRA dio el mismo resultado de reconocimiento que la búsqueda exhaustiva |
| Coste en visitas | En la red preconstruida de 10 000 conceptos, **642** nodos de media por consulta; **131** en la rama experimental con resumen más ajustado |
| Aprendizaje con nombre | En la prueba sintética, **33 % → 88 %** |
| Aprendizaje sin nombre | En torno al **40 %** (100 categorías) y al **7 %** (1000 categorías): aún débil |
| Escalado | El número de visitas crece casi en la misma proporción que el de conceptos; el crecimiento sublineal buscado **todavía no se ha logrado** en la versión principal |
| Superioridad | **No se ha demostrado** que NRA sea mejor que los métodos consolidados |

> **Puntos importantes**
>
> - «Descentralizado» describe hoy **la arquitectura, no el hardware**: los nodos forman parte de una simulación que se ejecuta en un único ordenador, dentro de un único programa. Lo descentralizado es la forma de tomar decisiones.
> - Mientras la envolvente sea segura, la poda no pierde el concepto correcto; solo puede fallar en una búsqueda parcial, con presupuesto o con el TTL agotado.
> - La mayoría de los componentes no son nuevos por separado; lo que se ensaya es hacerlos funcionar juntos en una arquitectura descentralizada.

Detalles: [Resultados y limitaciones](ES-Results-and-Limitations).

## Véase también

- [Inicio](ES-Home) · [NRA y redes neuronales](ES-NRA-vs-Neural-Networks) · [Primeros pasos](ES-Getting-Started) · [Resultados y limitaciones](ES-Results-and-Limitations)
- En inglés: [Networking Primer](EN-Networking-Primer) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Glossary](EN-Glossary)
