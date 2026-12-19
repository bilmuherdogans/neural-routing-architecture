🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · **日本語**

# はじめに

このページでは、NRA リポジトリのインストール、ResNet-50 の重みのダウンロード、テストの実行、カメラデモの起動、最初の教示までを説明します。リポジトリは研究用プロトタイプ（TRL 3）です。依存関係は `requirements.txt`（コア）と `requirements-demo.txt`（カメラデモ）にあり、コードは `src/` にあり、`pyproject.toml` によってパッケージとしてインストールします。継続的インテグレーションはありません。一部のファイルは意図的に配布されていません（末尾の「リポジトリに含まれないファイル」を参照）。

デモの画面はトルコ語です。以下でボタンや項目に触れるときは、トルコ語の原文を先に示し、括弧内に日本語訳を添えます。英語版の完全なデモガイドは [Webcam Demo Guide](EN-Webcam-Demo-Guide)（英語）、インストールとテストの詳細は [Installation and Testing](EN-Installation-and-Testing)（英語）にあります。

## 1. 必要なもの

| コンポーネント | 用途 | 備考 |
|---|---|---|
| Python 3.11 以上 | すべて | Python 3.13 で開発・テスト。本ページのコマンドは Python 3.13.7 で確認 |
| `numpy`、`scipy` | `src/nra/` コア、比較用ベースライン、デモのコア | 必須 |
| `pytest` | `tests/` と `src/comparison/tests/` | テスト用 |
| `matplotlib` | 図や論文の生成スクリプト | 図の生成時のみ |
| `torch`、`torchvision`、`Pillow` | ResNet-50 の目（`apps/webcam-demo/eye.py`、`eye_server.py`、ポート 8766）と画像を生成する測定スクリプト | 「目」のデモのみ。CPU 版で十分（試行時は `torch 2.10.0+cpu`、`torchvision 0.25.0+cpu`） |
| `resnet50-0676ba61.pth` | ResNet-50 の重み | リポジトリにはない。ダウンロード手順は下記 |
| `concept_formation==0.3.9`、`faiss-cpu==1.16.0` | 比較用ベースラインのクロスチェックのみ（`src/comparison/crosscheck/`） | 任意。`src/comparison/_vendor/` にインストール |

8 特徴の旧デモ（`apps/webcam-demo/server.py`、ポート 8765）は外部依存を必要としません。標準ライブラリ、numpy、scipy、リポジトリ内の `nra` パッケージで足ります。

## 2. インストール

### PowerShell（Windows）

```powershell

**表示言語。** 両方のページの右上に言語の選択欄があります：Türkçe、English、Deutsch、Français、Español、中文、العربية（右から左）、日本語。選択はブラウザーに記憶されます。変わるのは表示だけです。教えた内容、メモリ、サーバーはどの言語でも同じで、入力した名前は入力したとおりに表示されます。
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

（コード中のトルコ語コメントは「ResNet-50 の目を使うデモの場合のみ」という意味です。）

コードは `src/`（`src/nra/`、`src/comparison/`）にあります。`python -m pip install -e .` で両パッケージを編集可能モードでインストールすると、`python -m nra.…` と `python -m comparison.…` が使えます。`results/…` などの出力先が正しくなるよう、コマンドはリポジトリのルートで実行してください。`python -m pytest` はコアのテスト（`tests/`）と比較のテスト（`src/comparison/tests/`）を実行します。

Windows のコンソールでトルコ語の文字を出力するときにコードページのエラーが出る場合は、出力を UTF-8 にしてください：

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

比較実験は `PYTHONDONTWRITEBYTECODE=1` で実行されています（`src/nra/__pycache__` に書き込まないため）。同じ条件にしたい場合はこの環境変数も設定してください。

### ResNet-50 の重みのダウンロード

「目」のデモは、重みが `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` にあることを前提とします。このファイルは torchvision の ResNet-50 の重みです（約 97.8 MB、入手元 `download.pytorch.org`）。`eye.py` はこれを `torch.load(..., weights_only=True)` で読み込むだけで、ResNet を再学習しません。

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

torchvision は SHA-256 ダイジェストの先頭 8 文字をファイル名に入れています。ダウンロードしたファイルのダイジェストは `0676ba61` で始まるはずです。較正ファイル `apps/webcam-demo/eye_calibration_v1.npz`（64×2048 の射影、中心、尺度）はリポジトリにあります。これは実際のカメラデータではなく、ローカルのサンプル画像から生成した代替表現で計算されたものです。

### 任意：クロスチェック用パッケージ

```bash
python -m pip install --target src/comparison/_vendor --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

この 2 つの既製パッケージは、プロジェクト内で書かれた COBWEB/CLASSIT と HNSW のベースラインが弱く作られていないことを確かめるためだけに使います。実験の数値はプロジェクト自身のコードから得られています。

## 3. テストの実行

### コアのテスト

```bash
python -m pytest tests
```

- 107 個のテスト：0.1.0 の 95 個と 0.2 拡張の 12 個（`tests/test_ext_v02.py`）。
- 期待される結果：`107 passed`。Wiki 執筆時、ある 1 台のマシンで約 2.5 分かかりました。経営評価パッケージの記録では同じテスト群に 367 秒かかっています。所要時間はマシンによって異なります。
- 出力を短くするには `-q` を付けます。1 ファイルだけなら `python -m pytest tests/test_invariants.py -q`（INV-1 … INV-15）。

### 比較用ベースラインの単体テスト

```bash
python -m pytest src/comparison/tests -q
```

22 個のテスト（COBWEB/CLASSIT、HNSW、変換器、共通の採点器。シード 810–829）。執筆時は `22 passed`、約 20 秒でした。

### カメラデモのテスト

```bash
cd apps/webcam-demo
python -m unittest test_learning test_api
```

詳しい出力には `-v` を付けます。リポジトリ内のファイルだけで実行した場合の期待結果：

```text
Ran 9 tests
OK (skipped=5)
```

非公開のカメラ記録 `test_data/phone_regression.npz` がないと 4 個のテストがスキップされ、非公開の写真 `test_data/phone.jpg` がないと `test_api.py` の 1 個がスキップされます（任意の単一物体の JPEG を置けば実行されますが、実際の ResNet モデルを通すため重みファイルも必要です）。残りの 4 個は重みファイルがなくても合格しました。テストはユーザの記憶を変更しません。教示は一時フォルダに書き込まれます。

## 4. カメラデモの起動

> **NRA を試すには「目」デモ（ResNet-50）を使ってください：`apps/webcam-demo` で `python eye_server.py` を実行し（または `start.cmd` をダブルクリック）、http://localhost:8766 を開きます。** ポート 8765 の 8 数値デモは記録用に残した以前の実験で、テストには使いません。

```bash
cd apps/webcam-demo
python eye_server.py      # ResNet-50 gözü: http://localhost:8766
python server.py          # sekiz özellikli eski düzenek: http://localhost:8765
```

（コメント：1 行目は ResNet-50 の目、2 行目は 8 特徴の旧デモ。）

| | 8 個の数値の目 | 本物の目（推奨） |
|---|---|---|
| サーバ | `apps/webcam-demo/server.py` | `apps/webcam-demo/eye_server.py` |
| アドレス | `http://localhost:8765` | `http://localhost:8766` |
| ページ | `index.html` | `eye.html` |
| 目 | ブラウザが物体を 8 個の数値（色、明るさ、大きさ、縦横比、充填度、エッジ密度、色の多様さ）にまとめる | ResNet-50 が切り出し画像を 2048 個の数値にし、デモが 64 個に減らす |
| 答えを出すのは | NRA | 画面の主な答えは**サンプル記憶**が出す。NRA 自身の答えは `[NRA: …]` という注記として横に表示 |
| 記憶ファイル | `apps/webcam-demo/durum.pkl` | `apps/webcam-demo/goz_durum.pkl` |
| 同時に検証する候補 | 最大 8 | 最大 64 |
| 実験モード | なし | あり |

- Windows では `apps/webcam-demo\start.cmd` をダブルクリックすると「目」のサーバが起動します（`python eye_server.py` を実行）。
- 2 つのサーバは互いに独立しており、一方で教えたことはもう一方にはありません。ポートが異なるので同時に動かせます。
- サーバにはこのコンピュータからしかアクセスできません（`127.0.0.1` / `::1`）。ポートは環境変数 `PORT` で変更できます。
- サーバが準備完了を表示してからブラウザでアドレスを開いてください。本物の目はモデルの読み込みに数秒かかります。サーバのウィンドウは閉じないでください。HTML ファイルを直接（ダブルクリックで）開かず、常に `localhost` のアドレスを使ってください。コードを変更したら `Ctrl+C` でサーバを止めて再起動し、ページを再読み込みします。

## 5. 最初の教示（8766、手順）

1. **Kamerayı aç**（カメラを開く）を押し、ブラウザのカメラ許可を与えます。カメラが複数あれば **Kamerayı değiştir**（カメラを切り替える）で選びます。
2. 一定の照明と、無地のシンプルな背景を使います。
3. 画面から物を取り除き、**Boş arka planı kaydet**（空の背景を保存）を押します。ページはこの空の画像との差分で物体を見つけます。
4. 物体を見せます。画像中の**青く塗られた領域**が物体を覆うようにし、腕や影はこの領域の外に出します。
5. 青い領域が物体を覆わない、あるいは机にはみ出す場合は、**Ayarlar**（設定）を開き、**Mavi alan**（青い領域）のスライダーを動かします。右で狭く、左で広くなります。
6. **Nesnenin adı**（物体の名前）欄に名前を入力します（例：`kupa`＝カップ）。
7. **Göster ve öğret**（見せて教える）を少なくとも 3 回押します。押すたびに物体を少し回したり動かしたりします。同じ名前で 6〜10 通りの角度・距離・見え方を教えることを勧めます。
8. 別の物体に移るときは名前を変えます。前の物体を改善するには、その名前をもう一度入力するか、物体カードの **Bu nesneye örnek ekle**（この物体に例を追加）ボタンを使います。

注意：3 例は下限であり、あらゆる角度での認識を保証するものではありません。**Ayarlar**（設定）→ **Sahne**（シーン）で、シーンあたりの教示回数を 1〜30（既定 3）から選べます。1 回のレッスンではカメラを 1 台だけ使ってください。同じ物体でもカメラが違えば異なる数値になります。

### 認識とテスト

- **Bu ne?**（これは何？）は質問するだけで、何も教えません。8766 では **Öğret**（教える）カードの下にあります。
- **Göster ve öğret**（見せて教える）でテストしないでください。質問のたびに教示にもなり、結果を汚します。

| 応答 | 意味 |
|---|---|
| "Tanıyorum: kupa"（知っています：カップ） | 一意で明確な一致がある |
| "Emin değilim: A olabilir, ama B de yakın"（確信がありません：A かもしれないが B も近い） | 2 つの概念の間で迷っている。誤学習を避けるため、この遭遇はどちらにも書き込まない |
| "Tanımıyorum"（知りません） | どの概念にも十分似ていない。レッスンの初めには普通のこと |
| `[NRA: …]` の注記（8766） | NRA 自身の答え。主な答えはサンプル記憶から |
| "tanıyorum (geçici)"（知っています（暫定）） | 0.2 拡張 P3：一貫した 3 回の提示の後、NRA が暫定概念を報告する。あと数回の提示で恒久化する |

テストを再現可能にするには、各質問を 3 回ずつ行い、「3 回中何回正解か」を記録してください。

### 名前付け

本物の目（8766）では、入力した名前が「同じもの」という合図として NRA に渡されます（0.2 拡張 P2）。同じ名前で教えた画像は 1 つの概念にまとまります。名前欄が空なら似た画像が自動でグループ化され、後で **Öğrettiğin nesneler**（教えた物体）の欄から名前を付けられます。測定された効果：合成の 48 物体テストで、名前付き教示では NRA の正解率が 0.333 から 0.875 に上がり、名前なし教示では上がりませんでした。

### 連続認識と自動学習

8766 のページでは **Ne yapmak istiyorsun?**（何をしますか？）の下にある 3 枚のカード **Öğret**（教える）、**Tanı**（認識する）、**Kendi kendine öğren**（自分で学ぶ）でページの動作を選びます。カードを選んだだけでは何も始まりません。緑のボタン（**Tanımayı başlat** 認識を開始、**Öğrenmeyi başlat** 学習を開始）で動き、同じボタンで止まります。1 回見せるごとに保存する枚数はボタンの上で選べます（1〜20、既定 10）。8765 のページでは **Sürekli bak**（見続ける）と **Tanımadığını kendiliğinden öğren**（知らないものを自ら学習）が対応します。連続認識は質問するだけで教えません。緑のラベルは認識、琥珀色は「確信がありません」、暗い色は「知りません」です。自動学習は **Öğrenmeyi başlat** を押したあとだけ動きます（8765 では開くたびにオフで始まります）。**取り消せず、選別もしない**ため、画面に入った手や腕まで書き込むことがあります。テストには **Tanı** カードを使ってください。

### 記憶と実験モード

- 記憶は教示のたびにディスクへ書き込まれ、サーバ・ブラウザ・コンピュータを閉じても消えません。空の背景の保存は恒久的ではないので、ページを開くたびに保存し直してください。
- 状態ファイルは `pickle` 形式です。自分で作ったファイルだけを読み込んでください。
- **Tüm öğrenilenleri sil**（学習したものをすべて削除、8766）または **Her şeyi sil ve baştan başla**（すべて削除して最初から、8765）は、記憶・ログ・概念画像を削除します。元に戻せません。8766 では、このボタンは物のリストの下にある **Baştan başla**（最初からやり直す）の枠にあります。1 つの物だけを削除するには、そのカードの **Bu nesneyi sil**（この物を削除）を押します。ほかの物は残ります。
- 自分のプログラムで使う：**Başka bir sistemde kullan**（ほかのシステムで使う）から、教えた内容をファイルとしてダウンロードできます。[Integration Guide](EN-Integration-Guide)（英語）を参照してください。
- 8766 の **Teknik ayrıntılar ve bellek** にある **Deney modu**（実験モード）ボタンは、物体を名前ではなくグループと番号で指定するガイド付きテストを開始します。手順の詳細は英語ページ [Webcam Demo Guide](EN-Webcam-Demo-Guide) を参照してください。

## 6. 実用的なヒント

- **照明を一定に保つ。** 窓からの変化する光は測定値を揺らします。夕方に教えたものを昼に尋ねると認識しないことがあります。
- **シンプルな背景を使う**：平らな机、紙、壁。
- **手を青い領域に入れない。** 実際のカメラでの試行では、ペンを拳に握っているときや手が目立つとき、どちらの目もペンをほとんど認識しませんでした（56 問中 1〜2 問正解）。
- **1 つの物体だけで始めない。** 少なくとも 2〜3 個の異なる物体を交互に見せてください。認識するとは見分けることです。手だけを見せた 24 回のレッスンでは 24 回中 7 回しか認識されませんでしたが、途中でペンを教えると、同じ 24 回のうち 19 回が認識されました。
- **大きな物体はカメラから離す。** 青い領域が画面の 4 分の 1 を超えるとページが警告します。青い領域が画面の 29〜60% を占めた実カメラのレッスンでは、概念が 1 つも生まれませんでした。
- **毎回少し違う見せ方をする**：別の角度、姿勢、距離。システムは見た多様さの分だけ広く認識します。
- **細くて光る物体は難しい**：ペンのような物体は切り出し画像のごく一部（中央値 5.5%）しか占めません。
- **似た物体を見分けることは期待しない。** 目が 2 つの物体を異なる数値で捉えていなければ、NRA も区別できません。

## 7. プライバシー

- カメラ画像は**あなたのコンピュータから出ません**。インターネットへは何も送られず、サーバには `localhost` 経由でしかアクセスできません。
- 本物の目では、モデルに渡す 224×224 の画像片はディスクに書き込まれません。
- ディスクに書き込まれるもの：記憶ファイル（数値）、概念画像（小さな切り出し画像）、8766 での生の特徴値、実験記録。すべてローカルの `apps/webcam-demo/` 以下にあります。
- そのため、リポジトリにはカメラ画像・記憶状態・実験記録は一切ありません。これらは個人データです。共有する前に `resimler/`、`goz_resimler/`、`deney_kayitlari/`、`*.pkl` を自分で確認してください。

## 8. リポジトリに含まれないファイル

| ファイルまたはフォルダ | 内容 | 含まれない理由 | 影響 |
|---|---|---|---|
| `apps/webcam-demo/test_data/phone_regression.npz` | 記録した電話の系列の ResNet 特徴 | 非公開のカメラデータ | カメラテスト 4 個がスキップ。電話関連の測定スクリプトの一部が動かない |
| `apps/webcam-demo/test_data/phone.jpg` | 単一物体の写真 | 非公開の写真 | `test_api.py` がスキップ |
| `goz_durum.pkl`、`durum.pkl` と `*.bak` バックアップ | デモの現在の記憶状態 | 個人の作業状態 | 初回起動時は空の記憶で始まる |
| `goz_ornekler.f32`、`goz_ornekler.jsonl` | 2048個の特徴量の個別記録は既定で無効です。 | 個人のカメラデータ | `NRA_LOG_SAMPLES=1` |
| `resimler/`、`goz_resimler/` | 提示のサムネイル | 個人の写真 | 使用に伴い再生成される |
| `deney_kayitlari/` | 実験モードの記録 | 個人の実験記録 | なし |
| `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` | ResNet-50 の重み | 大きな外部バイナリ | 上記の手順でダウンロード |
| `experiments/v02-measurements/cok_nesne.npz`、`cok_nesne_sinama.npz` | 48 + 12 個の合成物体の ResNet 特徴 | 大きな中間データ | 一部の測定スクリプトが動かない。`multi_object_generate.py` で再生成可能（重みが必要） |
| `results/comparison/<段階>/durum/*.pkl` | 比較実験の学習ジョブが保存した NRA の状態 | 大きな中間シミュレーション状態 | 先に学習ジョブを再実行する必要がある |
| `src/comparison/_vendor/` | `faiss-cpu` と `concept_formation` | 外部からインストールするバイナリパッケージ | クロスチェック用スクリプトだけに影響 |

保存済みの実験結果（`results/` 以下の JSON、ログ、要約ファイル）はリポジトリにあり、レポート中の数値はこれらのファイルから読み取れます。

## 関連ページ

- [結果と限界](JA-Results-and-Limitations)
- [NRA と人工ニューラルネットワーク](JA-NRA-vs-Neural-Networks)
- 英語ページ：[Webcam Demo Guide](EN-Webcam-Demo-Guide)、[Installation and Testing](EN-Installation-and-Testing)、[Code Guide](EN-Code-Guide)、[Reproducing Experiments](EN-Reproducing-Experiments)、[FAQ](EN-FAQ)
- [ホーム](JA-Home)
