🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · **Español** · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Primeros pasos

Esta página resume la instalación, las pruebas y el uso del montaje con cámara. Se basa en las páginas en turco [TR-Kurulum-ve-Testler](TR-Kurulum-ve-Testler) y [TR-Kamera-Duzenegi-Kullanim-Kilavuzu](TR-Kamera-Duzenegi-Kullanim-Kilavuzu); versiones más detalladas en inglés: [Installation and Testing](EN-Installation-and-Testing) y [Webcam Demo Guide](EN-Webcam-Demo-Guide).

El repositorio es un prototipo de investigación (TRL 3). Las dependencias están en `requirements.txt` (núcleo) y `requirements-demo.txt` (montaje con cámara); el código está en `src/` y se instala como paquete mediante `pyproject.toml`; no hay integración continua. La interfaz del montaje con cámara está en turco; a continuación, los botones se citan con el original turco seguido de una traducción entre paréntesis.

## 1. Requisitos

| Componente | Para qué | Nota |
|---|---|---|
| Python 3.11 o posterior | Todo | Desarrollado y probado con Python 3.13; los comandos de esta página se probaron con Python 3.13.7 |
| `numpy`, `scipy` | Núcleo `src/nra/`, métodos de comparación, núcleo de los montajes con cámara | Obligatorio |
| `pytest` | `tests/` y `src/comparison/tests/` | Para las pruebas |
| `matplotlib` | Generadores de figuras y del artículo | Solo para figuras |
| `torch`, `torchvision`, `Pillow` | Ojo ResNet-50 (`apps/webcam-demo/eye.py`, `eye_server.py`, puerto 8766) y scripts de medición que generan imágenes | Solo para el montaje con ojo; basta la versión para CPU (probado con `torch 2.10.0+cpu`, `torchvision 0.25.0+cpu`) |
| `resnet50-0676ba61.pth` | Pesos de ResNet-50 | No están en el repositorio; descarga más abajo |
| `concept_formation==0.3.9`, `faiss-cpu==1.16.0` | Solo la verificación cruzada de los métodos de comparación (`src/comparison/crosscheck/`) | Opcional; se instala en `src/comparison/_vendor/` |

El montaje antiguo de ocho rasgos (`apps/webcam-demo/server.py`, puerto 8765) no necesita dependencias externas aparte de la biblioteca estándar, numpy, scipy y el paquete `nra` del repositorio.

## 2. Instalación

PowerShell (Windows):

```powershell

**Idioma de la interfaz.** Las dos páginas tienen un selector de idioma arriba a la derecha: Türkçe, English, Deutsch, Français, Español, 中文, العربية (de derecha a izquierda), 日本語. El navegador recuerda la elección. Solo cambia la presentación: lo que enseñas, la memoria y el servidor son iguales en todos los idiomas, y los nombres que escribes se muestran tal cual.
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Solo para el montaje con el ojo ResNet-50:
python -m pip install -r requirements-demo.txt
```

bash (Linux, macOS, Git Bash):

```bash
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Solo para el montaje con el ojo ResNet-50:
python -m pip install -r requirements-demo.txt
```

El código está en `src/` (`src/nra/`, `src/comparison/`). `python -m pip install -e .` instala ambos paquetes en modo editable, de modo que `python -m nra.…` y `python -m comparison.…` funcionan. Ejecute los comandos desde la raíz del repositorio para que las rutas de salida como `results/…` sean correctas. `python -m pytest` ejecuta las pruebas del núcleo (`tests/`) y las de la comparación (`src/comparison/tests/`).

Si la consola de Windows da un error de página de códigos con los caracteres turcos, pase la salida a UTF-8:

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

Las ejecuciones de comparación se hicieron con `PYTHONDONTWRITEBYTECODE=1` (para no escribir en `src/nra/__pycache__`); defina también esta variable si quiere reproducirlas igual.

### Descargar los pesos de ResNet-50

El montaje espera los pesos en `apps/webcam-demo/eye_model/resnet50-0676ba61.pth`. Son los pesos de ResNet-50 de torchvision (unos 97,8 MB; origen `download.pytorch.org`). `eye.py` solo los lee con `torch.load(..., weights_only=True)` y no reentrena ResNet.

PowerShell:

```powershell
New-Item -ItemType Directory -Force apps/webcam-demo\eye_model | Out-Null
Invoke-WebRequest -Uri https://download.pytorch.org/models/resnet50-0676ba61.pth -OutFile apps/webcam-demo\eye_model\resnet50-0676ba61.pth
Get-FileHash apps/webcam-demo\eye_model\resnet50-0676ba61.pth -Algorithm SHA256
```

bash:

```bash
mkdir -p apps/webcam-demo/eye_model
curl -L -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth https://download.pytorch.org/models/resnet50-0676ba61.pth
sha256sum apps/webcam-demo/eye_model/resnet50-0676ba61.pth
```

torchvision incluye en el nombre del archivo los ocho primeros caracteres del resumen SHA-256; el resumen del archivo descargado debe empezar por `0676ba61`. El archivo de calibración `apps/webcam-demo/eye_calibration_v1.npz` (proyección 64×2048, centro y escala) está en el repositorio.

### Opcional: paquetes de verificación cruzada

Los métodos de comparación (COBWEB/CLASSIT y HNSW) están implementados en el propio proyecto; los dos paquetes externos solo sirven para comprobar que esa implementación no es débil.

```bash
python -m pip install --target src/comparison/_vendor --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

## 3. Ejecutar las pruebas

Pruebas del núcleo:

```bash
python -m pytest tests
```

- 107 pruebas: 95 de la 0.1.0 y 12 de las extensiones 0.2 (`tests/test_ext_v02.py`). Resultado esperado: `107 passed`. La duración depende de la máquina, unos 2,5 minutos (367 segundos en otro registro).
- Añada `-q` para una salida más breve. Un solo archivo: `python -m pytest tests/test_invariants.py -q` (INV-1 … INV-15).

Pruebas unitarias de los métodos de comparación (22 pruebas, unos 20 segundos):

```bash
python -m pytest src/comparison/tests -q
```

Pruebas del montaje con cámara:

```bash
cd apps/webcam-demo
python -m unittest test_learning test_api
```

Con los archivos del repositorio, el resultado esperado es:

```text
Ran 9 tests
OK (skipped=5)
```

Cuatro pruebas de `test_learning.py` se omiten sin la grabación privada de cámara `test_data/phone_regression.npz`, y la de `test_api.py` sin la foto privada `test_data/phone.jpg`. Las pruebas no modifican la memoria del usuario; los aprendizajes se escriben en carpetas temporales.

## 4. Arrancar el montaje con cámara

> **Para probar NRA, use el Ojo (ResNet-50): ejecute `python eye_server.py` en `apps/webcam-demo` (o haga doble clic en `start.cmd`) y abra http://localhost:8766.** El montaje de ocho números del puerto 8765 es un experimento anterior que se conserva como referencia; no es el que hay que probar.

```bash
cd apps/webcam-demo
python eye_server.py      # ojo ResNet-50: http://localhost:8766
python server.py          # montaje antiguo de ocho rasgos: http://localhost:8765
```

En Windows, `apps/webcam-demo\start.cmd` (doble clic) arranca el servidor con ojo. Se recomienda el **puerto 8766**.

| | Ojo de ocho números | Ojo real (recomendado) |
|---|---|---|
| Dirección | `http://localhost:8765` | `http://localhost:8766` |
| Ojo | El navegador reduce el objeto a 8 números (color, brillo, tamaño, etc.) | ResNet-50 genera 2048 números y el montaje los reduce a 64 |
| Quién responde | NRA | La respuesta principal en pantalla la da la **memoria de ejemplos**; la respuesta de NRA aparece al lado como nota `[NRA: …]` |
| Archivo de memoria | `apps/webcam-demo/durum.pkl` | `apps/webcam-demo/goz_durum.pkl` |
| Candidatos evaluados a la vez | como máximo 8 | como máximo 64 |

- Los dos servidores son independientes; lo aprendido en uno no existe en el otro. Pueden estar abiertos a la vez.
- Los servidores solo son accesibles desde el propio ordenador (`127.0.0.1` / `::1`); el puerto se puede cambiar con la variable de entorno `PORT`.
- Abra la página cuando el servidor esté listo; cargar el modelo tarda unos segundos. No cierre la ventana del servidor. **No abra el archivo HTML directamente**; use siempre la dirección `localhost`.

## 5. Primer aprendizaje (puerto 8766)

1. Pulse **Kamerayı aç** («Abrir la cámara») y conceda el permiso de cámara. Si hay varias, elija con **Kamerayı değiştir** («Cambiar de cámara»).
2. Use una luz estable y un fondo sencillo de un solo color.
3. Deje el encuadre vacío y pulse **Boş arka planı kaydet** («Guardar el fondo vacío»). La página localiza el objeto por diferencia con esta imagen vacía.
4. Muestre el objeto. La **zona coloreada de azul** debe cubrirlo; el brazo y la sombra deben quedar fuera.
5. Si la zona azul no cubre el objeto o se desborda sobre la superficie, abra **Ayarlar** («Ajustes») y mueva el control deslizante de **Mavi alan** («Zona azul»): a la derecha la zona se ajusta más, a la izquierda se amplía.
6. Escriba un nombre en el campo **Nesnenin adı** («Nombre del objeto»), por ejemplo `kupa`.
7. Pulse **Göster ve öğret** («Mostrar y enseñar») al menos tres veces, girando o desplazando un poco el objeto cada vez. Se recomienda enseñar con el mismo nombre de 6 a 10 ángulos, distancias y aspectos distintos.
8. Para pasar a otro objeto, cambie el nombre. Para mejorar un objeto ya aprendido, vuelva a escribir su nombre o use el botón **Bu nesneye örnek ekle** («Añadir un ejemplo a este objeto») de su ficha.

Tres ejemplos son el mínimo, no una garantía de reconocimiento desde cualquier ángulo. En **Ayarlar** («Ajustes») → **Sahne** («Escena») puede elegirse entre 1 y 30 aprendizajes por escena (3 por defecto). Use una sola cámara por sesión: el mismo objeto genera números distintos en cámaras distintas.

## 6. Reconocer y probar

- **Bu ne?** («¿Qué es esto?») solo pregunta; no enseña nada. En 8766 está bajo la tarjeta **Öğret** («Enseñar»).
- **No** pruebe con **Göster ve öğret**: cada pregunta sería también una lección y contaminaría el resultado.

| Respuesta | Significado |
|---|---|
| «Tanıyorum: kupa» («Lo reconozco: taza») | Hay una coincidencia única y clara |
| «Emin değilim: A olabilir, ama B de yakın» («No estoy seguro: puede ser A, pero B también está cerca») | Duda entre dos conceptos; para no aprender mal, no asigna el encuentro a ninguno |
| «Tanımıyorum» («No lo reconozco») | No se parece lo suficiente a ningún concepto; es normal al principio de la sesión |
| Nota `[NRA: …]` (8766) | La respuesta propia de NRA; la respuesta principal viene de la memoria de ejemplos |
| «tanıyorum (geçici)» («lo reconozco (provisional)», 8766) | Extensión 0.2 P3: NRA informa de un concepto provisional tras tres presentaciones coherentes; unas cuantas más lo hacen permanente |

Para que las pruebas sean repetibles, haga cada pregunta tres veces y anote «cuántas de 3 son correctas».

**Poner nombre:** en 8766, el nombre escrito llega a NRA como señal de «la misma cosa» (extensión 0.2 P2); las imágenes enseñadas con el mismo nombre se reúnen en un solo concepto. Sin nombre, las imágenes parecidas se agrupan solas y pueden nombrarse después en **Öğrettiğin nesneler** («Objetos que has enseñado»). Se midió: en la prueba sintética de 48 objetos, la exactitud de NRA pasó de 0,333 a 0,875 con nombre, y sin nombre no mejoró.

**Reconocimiento continuo y aprendizaje autónomo:** en 8766, tres tarjetas bajo **Ne yapmak istiyorsun?** («¿Qué quieres hacer?») eligen lo que hace la página: **Öğret** («Enseñar»), **Tanı** («Reconocer») y **Kendi kendine öğren** («Aprender solo»); elegir una tarjeta no inicia nada: el botón verde (**Tanımayı başlat** – «Iniciar reconocimiento», **Öğrenmeyi başlat** – «Iniciar aprendizaje») arranca y el mismo botón para. Con la tarjeta **Tanı** (en 8765, la casilla **Sürekli bak**), un objeto que entra en el encuadre recibe una etiqueta en aproximadamente un segundo (verde = reconocido, ámbar = no está seguro, oscuro = no reconocido); este modo no enseña nada. La tarjeta **Kendi kendine öğren** («Aprender solo») solo funciona después de **Öğrenmeyi başlat**. Guarda por entrada en el encuadre tantas imágenes como el número elegido sobre el botón (de 1 a 20, 10 por defecto) cuando la respuesta es «Tanımıyorum». **No se puede deshacer y no es selectiva:** puede aprender todo lo que no reconozca, incluida su mano o su brazo. Para hacer pruebas, use la tarjeta **Tanı**.

**Usar en su programa:** en **Başka bir sistemde kullan** («Usar en otro sistema») lo enseñado se descarga en un archivo; véase la [Integration Guide](EN-Integration-Guide) (en inglés).

**Modo experimento (solo 8766):** el botón **Deney modu** («Modo experimento»), en **Teknik ayrıntılar ve bellek**, inicia una prueba guiada por grupos (KOLAY – «fácil», ÇİFT A–D – «pareja», BENZER YABANCI – «extraño parecido», FARKLI YABANCI – «extraño distinto»): 12 objetos enseñados en dos rondas (72 aprendizajes) y después 48 preguntas durante las que no se aprende nada. Los resultados se guardan **solo en local**, en JSON, en `apps/webcam-demo/deney_kayitlari/`.

**Memoria:** la memoria se escribe en disco tras cada aprendizaje y sobrevive al cierre del servidor, del navegador o del ordenador. En cambio, el fondo vacío guardado no es persistente: vuelva a guardarlo cada vez que abra la página. **Tüm öğrenilenleri sil** («Borrar todo lo aprendido», 8766) o **Her şeyi sil ve baştan başla** («Borrar todo y empezar de nuevo», 8765) eliminan la memoria, el registro y las imágenes de los conceptos, **sin posibilidad de deshacerlo**. En 8766 el botón está bajo la lista de objetos, en el recuadro **Baştan başla** («Empezar de nuevo»). Para borrar un solo objeto, use **Bu nesneyi sil** («Borrar este objeto») en su tarjeta; los demás objetos se conservan. Los archivos de estado están en formato `pickle`; cargue solo archivos creados por usted.

## 7. Consejos prácticos

- **Mantenga la luz constante.** La luz cambiante de una ventana altera las medidas; lo enseñado por la noche puede no reconocerse de día.
- **Use un fondo sencillo:** una mesa lisa, un papel o una pared.
- **Mantenga la mano fuera de la zona azul.** En la prueba con cámara real, cuando el bolígrafo estaba dentro del puño o la mano se veía claramente, ninguno de los dos ojos lo reconoció casi nunca (1–2 aciertos de 56 preguntas).
- **No empiece con un solo objeto.** Muestre al menos 2 o 3 objetos distintos de forma alterna. Reconocer es distinguir: en una sesión en la que solo se mostró la mano, se reconocían 7 de 24 presentaciones; tras enseñar además un bolígrafo, se reconocieron 19 de esas mismas 24 (8765).
- **Aleje de la cámara los objetos grandes.** Si la zona azul supera la cuarta parte de la imagen, la página avisa. En una sesión en la que cubría entre el 29 y el 60 % de la imagen no nació ningún concepto.
- **Muestre el objeto de forma algo distinta cada vez:** otro ángulo, postura o distancia. El sistema reconoce con la amplitud de la variedad que ha visto.
- **Los objetos finos y brillantes son difíciles.** Un bolígrafo ocupa una parte pequeña del recorte (mediana 5,5 %).
- **No espere que distinga objetos parecidos.** Si el ojo no ve dos objetos como números distintos, NRA tampoco puede separarlos.

Límites conocidos: no hay un botón de «incorrecto» para corregir; lo aprendido mal solo se arregla borrándolo y volviendo a enseñarlo. El ojo de ocho números no es un reconocimiento real de objetos. En el montaje de ocho números, los parámetros están reducidos para las pruebas en directo (6 presentaciones para un candidato y 8 para la prueba; los valores congelados de la especificación son 10 y 30), por lo que su comportamiento no es directamente comparable con los experimentos de los informes.

## 8. Privacidad

- La imagen de la cámara **no sale de su ordenador**; no se envía nada a Internet.
- Los servidores solo son accesibles a través de `localhost`.
- Con el ojo real, el recorte de 224×224 que va al modelo no se escribe en disco.
- Se escriben en disco: el archivo de memoria (números), las imágenes de los conceptos (pequeños recortes; `apps/webcam-demo/resimler/` o `apps/webcam-demo/goz_resimler/`) y los registros de experimentos; todo en local, bajo `apps/webcam-demo/`.
- El registro separado de 2048 características está desactivado por defecto. `NRA_LOG_SAMPLES=1` → `apps/webcam-demo/goz_ornekler.f32`, `goz_ornekler.jsonl`
- Si su cara entró en la zona azul, también aparece en la imagen del concepto. Revise `resimler/`, `goz_resimler/`, `deney_kayitlari/` y los archivos `*.pkl` antes de compartir nada.

## 9. Archivos que no están en el repositorio

Los siguientes archivos **no se distribuyen a propósito** (datos privados de cámara, estados de memoria en uso, estados intermedios grandes, paquetes instalados desde fuera):

| Archivo o carpeta | Contenido | Efecto |
|---|---|---|
| `apps/webcam-demo/test_data/phone_regression.npz` | Rasgos ResNet de una secuencia grabada de un teléfono (24 aprendizajes + 1 consulta) | Se omiten 4 pruebas de cámara; algunas mediciones del teléfono en `experiments/v02-measurements/` no se ejecutan |
| `apps/webcam-demo/test_data/phone.jpg` | Foto de un único objeto | Se omite `test_api.py` |
| `goz_durum.pkl`, `durum.pkl`, `*.bak` | Estados de memoria en uso | Los montajes arrancan con la memoria vacía |
| `goz_ornekler.f32`, `goz_ornekler.jsonl` | El registro separado de 2048 características está desactivado por defecto. | `NRA_LOG_SAMPLES=1` |
| `resimler/`, `goz_resimler/` | Imágenes pequeñas de las presentaciones | Se vuelven a crear con el uso |
| `deney_kayitlari/` | Registros del modo experimento | — |
| `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` | Pesos de ResNet-50 | Se descargan como se indica arriba |
| `experiments/v02-measurements/cok_nesne.npz`, `cok_nesne_sinama.npz` | Rasgos ResNet de 48 + 12 objetos sintéticos | Algunos scripts de medición no se ejecutan; pueden regenerarse con `multi_object_generate.py` (requiere los pesos de ResNet) |
| `results/comparison/<fase>/durum/*.pkl` | Estados de NRA guardados por las ejecuciones de comparación | Primero hay que volver a ejecutar el trabajo de aprendizaje |
| `src/comparison/_vendor/` | `faiss-cpu` y `concept_formation` | Solo afecta a la verificación cruzada |

Los resultados de los experimentos guardados (archivos JSON, registros y resúmenes en `results/`) sí están en el repositorio; las cifras de los informes pueden leerse en ellos. Para reproducir los experimentos: [Reproducing Experiments](EN-Reproducing-Experiments) (en inglés).

## Véase también

- [Inicio](ES-Home) · [Arquitectura](ES-Architecture) · [NRA y redes neuronales](ES-NRA-vs-Neural-Networks) · [Resultados y limitaciones](ES-Results-and-Limitations)
- En inglés: [Installation and Testing](EN-Installation-and-Testing) · [Webcam Demo Guide](EN-Webcam-Demo-Guide) · [Code Guide](EN-Code-Guide) · [FAQ](EN-FAQ)
