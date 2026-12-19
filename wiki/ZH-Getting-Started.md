🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · **中文** · [العربية](AR-Home) · [日本語](JA-Home)

# 入门指南

本页说明如何安装 NRA 仓库、下载 ResNet-50 权重、运行测试、启动摄像头演示并完成第一次教学。仓库是研究原型（TRL 3）：依赖项写在 `requirements.txt`（核心）和 `requirements-demo.txt`（摄像头演示）中；代码位于 `src/` 下，通过 `pyproject.toml` 作为包安装；没有持续集成。有些文件刻意不随仓库分发（见文末“仓库中不包含的文件”）。

演示界面是土耳其语的。下文引用按钮和选项时，先给出土耳其语原文，括号内为中文译文。完整的英文版演示指南见 [Webcam Demo Guide](EN-Webcam-Demo-Guide)（英文），完整的安装与测试说明见 [Installation and Testing](EN-Installation-and-Testing)（英文）。

## 1. 环境要求

| 组件 | 用途 | 说明 |
|---|---|---|
| Python 3.11 或更高 | 全部 | 项目用 Python 3.13 开发和测试；本页命令在 Python 3.13.7 上试过 |
| `numpy`、`scipy` | `src/nra/` 核心、比较基线、演示核心 | 必需 |
| `pytest` | `tests/` 与 `src/comparison/tests/` | 运行测试需要 |
| `matplotlib` | 图表与论文生成脚本 | 仅生成图表时需要 |
| `torch`、`torchvision`、`Pillow` | ResNet-50 眼睛（`apps/webcam-demo/eye.py`、`eye_server.py`，端口 8766）及生成图像的测量脚本 | 仅“眼睛”演示需要；CPU 版本即可（试验时为 `torch 2.10.0+cpu`、`torchvision 0.25.0+cpu`） |
| `resnet50-0676ba61.pth` | ResNet-50 权重 | 不在仓库中；下载步骤见下文 |
| `concept_formation==0.3.9`、`faiss-cpu==1.16.0` | 仅用于比较基线的交叉核查（`src/comparison/crosscheck/`） | 可选；安装到 `src/comparison/_vendor/` |

八特征的旧版演示（`apps/webcam-demo/server.py`，端口 8765）不需要额外依赖：标准库、numpy、scipy 和仓库中的 `nra` 包即可。

## 2. 安装

### PowerShell（Windows）

```powershell

**界面语言。** 两个页面的右上角都有语言选择器：Türkçe、English、Deutsch、Français、Español、中文、العربية（从右到左）、日本語。浏览器会记住你的选择。改变的只是显示：你教的内容、记忆和服务器在所有语言下都相同，你输入的名称按原样显示。
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Yalnızca ResNet-50 gözlü düzenek için:
python -m pip install -r requirements-demo.txt
```

### bash（Linux、macOS、Git Bash）

```bash
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Yalnızca ResNet-50 gözlü düzenek için:
python -m pip install -r requirements-demo.txt
```

（代码块中的土耳其语注释意为“仅用于带 ResNet-50 眼睛的演示”。）

代码位于 `src/`（`src/nra/`、`src/comparison/`）。`python -m pip install -e .` 以可编辑模式安装这两个包，之后 `python -m nra.…` 和 `python -m comparison.…` 即可运行。请在仓库根目录运行命令，这样 `results/…` 等输出路径才会正确。`python -m pytest` 同时运行核心测试（`tests/`）和对比测试（`src/comparison/tests/`）。

如果 Windows 控制台输出土耳其语字符时出现代码页错误，请把输出改为 UTF-8：

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

比较实验是在 `PYTHONDONTWRITEBYTECODE=1` 下运行的（避免写入 `src/nra/__pycache__`）；如需完全一致，也请设置该环境变量。

### 下载 ResNet-50 权重

“眼睛”演示期望权重位于 `apps/webcam-demo/eye_model/resnet50-0676ba61.pth`。该文件是 torchvision 的 ResNet-50 权重（约 97.8 MB，来源 `download.pytorch.org`）。`eye.py` 只通过 `torch.load(..., weights_only=True)` 读取它，不会重新训练 ResNet。

PowerShell：

```powershell
New-Item -ItemType Directory -Force apps/webcam-demo\eye_model | Out-Null
Invoke-WebRequest -Uri https://download.pytorch.org/models/resnet50-0676ba61.pth -OutFile apps/webcam-demo\eye_model\resnet50-0676ba61.pth
Get-FileHash apps/webcam-demo\eye_model\resnet50-0676ba61.pth -Algorithm SHA256
```

bash：

```bash
mkdir -p apps/webcam-demo/eye_model
curl -L -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth https://download.pytorch.org/models/resnet50-0676ba61.pth
sha256sum apps/webcam-demo/eye_model/resnet50-0676ba61.pth
```

torchvision 会把 SHA-256 摘要的前八个字符写进文件名；下载文件的摘要应以 `0676ba61` 开头。校准文件 `apps/webcam-demo/eye_calibration_v1.npz`（64×2048 投影、中心和尺度）已在仓库中；它是用本地示例图像生成的替代表示计算的，而非真实摄像头数据。

### 可选：交叉核查包

```bash
python -m pip install --target src/comparison/_vendor --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

这两个现成的包只用来确认项目内自行编写的 COBWEB/CLASSIT 和 HNSW 基线没有写得过弱；实验数字来自项目自己的代码。

## 3. 运行测试

### 核心测试

```bash
python -m pytest tests
```

- 107 个测试：0.1.0 的 95 个 + 0.2 扩展的 12 个（`tests/test_ext_v02.py`）。
- 预期结果：`107 passed`。编写 Wiki 时在一台机器上约耗时 2.5 分钟；管理评估包记录中同一套测试耗时 367 秒。时间因机器而异。
- 加 `-q` 输出更简洁。单个文件：`python -m pytest tests/test_invariants.py -q`（INV-1 … INV-15）。

### 比较基线的单元测试

```bash
python -m pytest src/comparison/tests -q
```

22 个测试（COBWEB/CLASSIT、HNSW、转换器和公共评分器；种子 810–829），编写时结果为 `22 passed`，约 20 秒。

### 摄像头演示测试

```bash
cd apps/webcam-demo
python -m unittest test_learning test_api
```

加 `-v` 可看详细输出。用仓库中现有文件运行的预期结果：

```text
Ran 9 tests
OK (skipped=5)
```

其中 4 个测试缺少私有摄像头记录 `test_data/phone_regression.npz` 时会被跳过，`test_api.py` 的 1 个测试缺少私有照片 `test_data/phone.jpg` 时会被跳过（放入任意单个物体的 JPEG 即可运行，但它会经过真实 ResNet 模型，因此也需要权重文件）。其余 4 个测试在没有权重文件时也能通过。测试不会改动用户的记忆，教学写入临时文件夹。

## 4. 启动摄像头演示

> **测试 NRA 请使用“眼睛”演示（ResNet-50）：在 `apps/webcam-demo` 中运行 `python eye_server.py`（或双击 `start.cmd`），然后打开 http://localhost:8766。** 端口 8765 上的八数字演示是保留作参考的早期实验，不用于测试。

```bash
cd apps/webcam-demo
python eye_server.py      # ResNet-50 gözü: http://localhost:8766
python server.py          # sekiz özellikli eski düzenek: http://localhost:8765
```

（注释：第一行为 ResNet-50 眼睛，第二行为八特征旧版演示。）

| | 八个数的眼睛 | 真实眼睛（推荐） |
|---|---|---|
| 服务器 | `apps/webcam-demo/server.py` | `apps/webcam-demo/eye_server.py` |
| 地址 | `http://localhost:8765` | `http://localhost:8766` |
| 页面 | `index.html` | `eye.html` |
| 眼睛 | 浏览器把物体降为 8 个数（颜色、亮度、大小、长宽比、填充度、边缘密度、颜色多样性） | ResNet-50 把裁剪图像转为 2048 个数，再降到 64 个 |
| 谁给出答案 | NRA | 屏幕上的主答案来自**样本记忆**；NRA 自己的答案以 `[NRA: …]` 注释显示在旁边 |
| 记忆文件 | `apps/webcam-demo/durum.pkl` | `apps/webcam-demo/goz_durum.pkl` |
| 同时检验的候选 | 最多 8 个 | 最多 64 个 |
| 实验模式 | 无 | 有 |

- 在 Windows 上，双击 `apps/webcam-demo\start.cmd` 即可启动“眼睛”服务器（它运行 `python eye_server.py`）。
- 两个服务器互相独立，在一个里教的东西另一个里没有；端口不同，可同时运行。
- 服务器只能从本机访问（`127.0.0.1` / `::1`）；端口可用环境变量 `PORT` 修改。
- 服务器显示“就绪”后再在浏览器中打开地址；真实眼睛需要几秒钟加载模型。不要关闭服务器窗口，也不要直接双击打开 HTML 文件，始终使用 `localhost` 地址。代码改动后用 `Ctrl+C` 停止服务器、重新启动并刷新页面。

## 5. 第一次教学（8766，逐步）

1. 点击 **Kamerayı aç**（打开摄像头）并允许浏览器使用摄像头。有多个摄像头时用 **Kamerayı değiştir**（切换摄像头）选择。
2. 使用稳定的光照和简洁的单色背景。
3. 清空画面，点击 **Boş arka planı kaydet**（保存空背景）。页面通过与这张空图像的差异来找到物体。
4. 展示物体。图像中**被涂成蓝色的区域**应覆盖物体，手臂和阴影应留在该区域之外。
5. 如果蓝色区域没有覆盖物体或溢出到桌面，打开 **Ayarlar**（设置），移动 **Mavi alan**（蓝色区域）下的滑块：向右变窄，向左变宽。
6. 在 **Nesnenin adı**（物体名称）一栏输入名称（例如 `kupa`，意为“杯子”）。
7. 至少点击 3 次 **Göster ve öğret**（展示并教学），每次稍微转动或移动物体。建议用同一名称教 6–10 个不同角度、距离和外观。
8. 换到另一个物体时修改名称。要改进旧物体，重新输入它的名称，或使用物体卡片上的 **Bu nesneye örnek ekle**（为此物体添加样本）按钮。

说明：三个样本只是下限，不保证从任何角度都能识别。在 **Ayarlar**（设置）→ **Sahne**（场景）中可设置每个场景的教学次数（1–30，默认 3）。一次课程中只用一个摄像头：同一物体在不同摄像头下会产生不同的数字。

### 识别与测试

- **Bu ne?**（这是什么？）只提问，不教任何东西。在 8766 中它位于 **Öğret**（教）卡片下方。
- 不要用 **Göster ve öğret**（展示并教学）来测试：每次提问同时也是一次教学，会污染结果。

| 回答 | 含义 |
|---|---|
| "Tanıyorum: kupa"（我认识：杯子） | 有唯一且明确的匹配 |
| "Emin değilim: A olabilir, ama B de yakın"（不确定：可能是 A，但 B 也很接近） | 卡在两个概念之间；为避免学错，这次遭遇不写入任何一方 |
| "Tanımıyorum"（我不认识） | 与任何概念都不够相似；课程开始时属正常 |
| `[NRA: …]` 注释（8766） | NRA 自己的答案；主答案来自样本记忆 |
| "tanıyorum (geçici)"（我认识（临时）） | 0.2 扩展 P3：三次一致展示后 NRA 报告临时概念，再展示几次即可固化 |

为使测试可重复，每个问题问三次，并记录“3 次中对几次”。

### 命名

在真实眼睛（8766）中，输入的名称作为“同一事物”的信号传给 NRA（0.2 扩展 P2），用同一名称教的图像汇入同一概念。名称为空时，相似图像会自动分组，之后可在 **Öğrettiğin nesneler**（你教过的物体）部分命名。已测量的效果：在合成的 48 物体测试中，命名教学使 NRA 准确率从 0.333 升至 0.875，无命名教学则没有提升。

### 连续识别与自动学习

在 8766 页面中，**Ne yapmak istiyorsun?**（你想做什么？）下的三张卡片决定页面的行为：**Öğret**（教）、**Tanı**（识别）和 **Kendi kendine öğren**（自主学习）；选择卡片不会启动任何操作：绿色按钮（**Tanımayı başlat** 开始识别、**Öğrenmeyi başlat** 开始学习）启动，再按一次停止；每次展示保存的图像数量可在按钮上方选择（1–20，默认 10）；在 8765 页面中是 **Sürekli bak**（持续观察）和 **Tanımadığını kendiliğinden öğren**（自行学习不认识的东西）。连续识别只提问不教学：绿色标签表示认识，琥珀色表示“不确定”，深色表示“不认识”。自动学习只有在按下 **Öğrenmeyi başlat** 后才运行；它**不可撤销且不加选择**，可能把进入画面的手或手臂也写进去——测试时请使用 **Tanı** 卡片。

### 记忆与实验模式

- 记忆在每次教学后写入磁盘，关闭服务器、浏览器或计算机都不会删除它。空背景记录不是永久的，每次打开页面都要重新保存。
- 状态文件为 `pickle` 格式，只加载自己生成的文件。
- **Tüm öğrenilenleri sil**（删除所有已学内容，8766）或 **Her şeyi sil ve baştan başla**（全部删除并重新开始，8765）会删除记忆、日志和概念图片，不可撤销。在 8766 中，该按钮位于物体列表下方的 **Baştan başla**（重新开始）框中。只删除一个物体时，请按该物体卡片上的 **Bu nesneyi sil**（删除此物体）；其他物体保留。
- 在自己的程序中使用：在 **Başka bir sistemde kullan**（在其他系统中使用）中可把教过的内容下载为文件；见 [Integration Guide](EN-Integration-Guide)（英文）。
- 8766 的 **Teknik ayrıntılar ve bellek** 部分中的 **Deney modu**（实验模式）按钮会启动引导式测试，按组和序号（而非名称）要求展示物体；完整流程见英文页面 [Webcam Demo Guide](EN-Webcam-Demo-Guide)。

## 6. 实用技巧

- **保持光照稳定。** 窗外变化的光线会使测量漂移；晚上教的东西白天问可能识别不出。
- **使用简洁的背景**：平整的桌面、纸或墙。
- **手不要进入蓝色区域。** 在真实摄像头试验中，笔握在拳头里或手很显眼时，两种眼睛几乎都认不出笔（56 个问题中只对 1–2 个）。
- **不要只用一个物体开始。** 至少轮流展示 2–3 个不同物体：识别就是区分。在只展示手的 24 次课程中，24 次里只有 7 次被识别；中间教了一支笔之后，同样的 24 次有 19 次被识别。
- **大物体远离摄像头。** 蓝色区域超过画面四分之一时页面会警告。在一次蓝色区域占画面 29–60% 的真实摄像头课程中，没有任何概念诞生。
- **每次展示都稍有不同**：不同角度、姿态、距离。系统识别的范围与它见过的多样性一样宽。
- **细而反光的物体很难**：笔之类的物体只占裁剪画面的一小部分（中位数 5.5%）。
- **不要指望区分相似物体。** 如果眼睛看不出两个物体的数字差异，NRA 也区分不了。

## 7. 隐私

- 摄像头图像**不会离开你的计算机**，不向互联网发送任何内容；服务器只能通过 `localhost` 访问。
- 在真实眼睛中，送入模型的 224×224 图块不写入磁盘。
- 写入磁盘的内容：记忆文件（数字）、概念图片（小的裁剪图）、8766 中的原始特征数字以及实验记录，全部位于本地的 `apps/webcam-demo/` 下。
- 因此仓库中没有任何摄像头图像、记忆状态或实验记录——它们是个人数据。分享前请自行检查 `resimler/`、`goz_resimler/`、`deney_kayitlari/` 和 `*.pkl` 文件。

## 8. 仓库中不包含的文件

| 文件或文件夹 | 内容 | 为何不包含 | 影响 |
|---|---|---|---|
| `apps/webcam-demo/test_data/phone_regression.npz` | 记录的手机序列的 ResNet 特征 | 私有摄像头数据 | 4 个摄像头测试被跳过；部分手机测量脚本无法运行 |
| `apps/webcam-demo/test_data/phone.jpg` | 单个物体照片 | 私有照片 | `test_api.py` 被跳过 |
| `goz_durum.pkl`、`durum.pkl` 及 `*.bak` 备份 | 演示的实时记忆状态 | 个人工作状态 | 演示首次启动时记忆为空 |
| `goz_ornekler.f32`、`goz_ornekler.jsonl` | 默认不单独记录2048个特征。 | 个人摄像头数据 | `NRA_LOG_SAMPLES=1` |
| `resimler/`、`goz_resimler/` | 展示的缩略图 | 个人照片 | 使用时重新生成 |
| `deney_kayitlari/` | 实验模式记录 | 个人实验记录 | 无 |
| `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` | ResNet-50 权重 | 大型外部二进制文件 | 按上文步骤下载 |
| `experiments/v02-measurements/cok_nesne.npz`、`cok_nesne_sinama.npz` | 48 + 12 个合成物体的 ResNet 特征 | 大型中间数据 | 部分测量脚本无法运行；可用 `multi_object_generate.py` 重新生成（需要权重） |
| `results/comparison/<阶段>/durum/*.pkl` | 比较实验学习任务保存的 NRA 状态 | 大型中间模拟状态 | 需先重新运行学习任务 |
| `src/comparison/_vendor/` | `faiss-cpu` 与 `concept_formation` | 外部安装的二进制包 | 仅影响交叉核查脚本 |

已保存的实验结果（`results/` 下的 JSON、日志和摘要文件）都在仓库中，报告中的数字可从这些文件读出。

## 另见

- [结果与局限](ZH-Results-and-Limitations)
- [NRA 与人工神经网络](ZH-NRA-vs-Neural-Networks)
- 英文页面：[Webcam Demo Guide](EN-Webcam-Demo-Guide)、[Installation and Testing](EN-Installation-and-Testing)、[Code Guide](EN-Code-Guide)、[Reproducing Experiments](EN-Reproducing-Experiments)、[FAQ](EN-FAQ)
- [首页](ZH-Home)
