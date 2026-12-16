🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · **日本語**

# アーキテクチャ：ルーティングの論理を学習へ

このページでは、NRA（Neural Routing Architecture、ニューラル・ルーティング・アーキテクチャ）の仕組みをリファレンスの水準で説明します。概念＝ノードの原則、隣接ノードとだけのメッセージ交換、内容によるルーティング、エンベロープと安全な上界、正しい概念を見落とさない枝刈り、認識しきい値と「これは知りません」という応答、そして二速の学習（統計量の更新と、候補概念の誕生・検証・定着）です。基本的な説明は論文の第 4 節に、厳密な定義は凍結済みの仕様（`docs/spec/nra-v0.1-specification.tr.md`、バージョン 0.1.0）と `src/nra/` パッケージのコードに基づきます。NRA は研究用プロトタイプ（TRL 3）です。ルーティング部分はテストで正しく動作していますが、既存手法より優れていることは示されていません。

## 1. 概要

NRA では：

- **各概念は 1 つのノードで表されます。**
- ノードは**直接つながった隣接ノードとだけ**メッセージを交換します。
- 観測（たとえばカメラに映った物体の数値特徴）はネットワークに入り、パケットのように**ホップごとに進んで**、自分が属する概念を探します。
- ネットワークのパケットとの違い：**認識メッセージには宛先アドレスがなく、メッセージの内容に従ってルーティングされます。**

![図 6：NRA における認識——上界が認識しきい値を下回る枝は展開されない。数値は例示。](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-06-recognition.ja.png)

*図 6：NRA における認識——上界が認識しきい値を下回る枝は展開されない。数値は例示（図中のラベルはトルコ語）。*

この構造の中心にあるのは**要約**です。各ノードは、その配下のすべての概念がある観測に与えうる最高スコアに対する**安全な上界**を公開します。この上界が認識しきい値を下回るなら、その枝には入りません。正しい概念がその枝にないことが確実だからです。こうして「赤い車」の観測は「果物」の枝をまったく通りません。この除外は**正しい概念を見落とす危険なしに**行われます。

学習も**局所的**で、**二つの速度**で行われます。遭遇のたびに関係するノードの統計量が即座に更新され、新しい概念の誕生のような構造変化は別段階で行われます。**どの段階でもシステム全体を最初から学習し直すことはありません。**

## 2. ネットワークから NRA への対応表

（ネットワーク概念の詳細は英語ページ [Networking Primer](EN-Networking-Primer) を参照。）

| コンピュータネットワーク | NRA | 仕様上の対応 |
|---|---|---|
| ルータ | ノード（概念、またはルーティング専用のインデックスノード） | `CONCEPT`、`INDEX` ノード（§3.1） |
| ルーティングテーブル | 自分の子だけを含む有限のローカルテーブル | `routing_table`、最大 `index_capacity` 件（§7.1） |
| 経路集約（「`10.20.0.0/16` は自分の後ろにある」） | エンベロープ：ノード配下のすべての概念を覆う要約 | `envelope`（§7.2） |
| 最長一致で出力インタフェースを選ぶ | エンベロープから計算した安全な上界に基づき展開する枝を選ぶ | 枝刈り規則（§7.4） |
| ルーティング更新（OSPF LSA） | 概念が変化したとき、その要約を親に広告する | `PROTOTYPE_UPDATE` メッセージ（§6.3、§7.2） |
| TTL | クエリの深さ制限 | ヘッダフィールド `ttl`。`RECOGNIZE` ごとに 1 減る（§6.2、§7.3） |
| 「宛先到達不能」（ICMP） | 「これは知りません」 | クエリ状態 `NO_MATCH`（§6.4） |
| 新しいネットワークの広告 | 新しい概念の誕生 | 誕生：プール → 候補 → 試用期間 → 有効化（§9.2） |

仕様とコードに登場するその他のたとえ：

| ネットワーク | NRA | 注記 |
|---|---|---|
| OSPF Hello | `NEIGHBOR_HELLO` メッセージ | 仕様上は予約済み。損失のない v0.1 では**使われない**（§6.3） |
| 使われない ARP/MAC エントリの削除 | 検証に通らなかった候補の引退 | §9.2 |
| `traceroute` | クエリ出力の `execution_path`、展開されなかった枝、競合候補 | §7.5 |
| BGP 的な概念共有、VLAN 的な感覚の分離、DNS 的な言語との結び付け | v0.1 の**対象外**。後のバージョンに先送り | §1.4 |

## 3. 基本原則

仕様（§1.2）の 6 原則：

| # | 原則 | 意味 |
|---|---|---|
| 1 | ID・意味・アクセスは分離されている | 概念のアドレスが ID を決め、学習された結合がそこへの到達方法を決める |
| 2 | アクセスは分散している | 構造化メッセージ、安全な上界、有限のローカルテーブルを使う。**中央の概念テーブルはない** |
| 3 | 学習は二速 | 遭遇は局所統計を更新し、構造変化は独立した証拠で検証される |
| 4 | 記憶は選択的 | 統計量、学習サンプル、保護された証拠、エピソード記憶は互いに分けられている |
| 5 | 成否は実験で決まる | NRA が既存手法より良くないことも、有効な実験結果である |
| 6 | 三つの関係は分離されている | 意味的関係、ルーティング関係、統計的帰属を同じ結合や同じカウンタに載せない |

## 4. ノードの種類と ID

| 種類 | 役割 | 概念か？ | ID 空間 |
|---|---|---|---|
| `ENTRY` | クエリを開始・集約する（集約者）。有限の入口テーブルを持つ | いいえ | `ENTRY-n` |
| `BACKGROUND` | 全遭遇の分布（`p_0`）とシーン総数（`N`）を保持 | いいえ | なし |
| `CONCEPT` | 学習された概念。アクティブな処理ノード | はい | `CONCEPT_n` |
| `INDEX` | ルーティング専用。要約エンベロープを持つ | いいえ | `INDEX_n` |
| `CANDIDATE` | 試用期間中の候補。「影」で評価される | まだ | `CONCEPT_n`（予約） |

> **規則：** すべての概念はノードですが、すべてのノードが概念というわけではありません。`INDEX` ノードはルーティングだけを行い、概念名や意味を持たず、答えとして返されることもありません。`BACKGROUND` は共通の統計的参照であり、**概念の目録ではありません**。

**ID の規則：** ID は**フラットで意味を持たない恒久的**な番号で、カテゴリや位置の情報を持ちません。一度割り当てられたら**再利用されません**（引退した候補や統合された概念の ID も含む）。統合後、古い ID は `MERGED_INTO` 記録として残り、それへの参照は新しい ID に解決されます。**名前は ID の一部ではありません**。カメラデモでユーザが付けた名前（「カップ」など）は、ノードの ID に付けられたラベルです。ID は不変の番号、位置はネットワーク内での現在の接続上の位置、意味は時間とともに学習された分布と関係です。

`CONCEPT` ノードが保持する状態：`concept_id`、`status`（`ACTIVE` または `MERGED_INTO:<id>`）、`birth_prior`（誕生時に得て以後変わらない事前分布）、`exclusive_stats`（このノードが直接所有する遭遇の十分統計量）、`aggregate_stats`（このノードと重複しないすべての子孫の十分統計量）、`semantic_parents`／`semantic_children`、`association_out`（外向きの連想結合とカウンタ）、`routing_table`（子エントリと各エンベロープの写し）、`envelope`（親に公開するサブネットのエンベロープ）、`active_sample`（リザーバサンプル、既定で最大 64）、`scene_count`、`aggregate_scene_count`、`typical_evidence`、`episodes`（エピソード記憶、既定で最大 20）。

> **プロトコルの規則はノードに置かれません。** すべてのノードが同じプロトコルを実行し、ノードごとに異なるのは状態だけです。

## 5. 結合とカウンタ

| 種類 | 意味 | 循環 | 認識に使うか |
|---|---|---|---|
| 特殊化 A → B | B は A のより特殊な形 | 禁止 | はい |
| 連想 A → B | A が見えるとき、同じシーンに B も見える | 可 | **いいえ**（想起に使う） |
| インデックス P → X | 意味を持たず、ルーティングだけ | 禁止 | はい |
| ショートカット `ENTRY` → X | 意味を持たず、早い段階で良い候補を与える | なし | はい |

結合は**有向**です。各結合は、その種類に固有の 1 つの確率を**2 つのカウンタ**（何回試されたか、何回役立ったか）として持ちます。比が強さを、試行回数が信頼度を与え、Beta 事前分布で解釈されます。類似度は結合に保存されず、2 つの分布から計算されます。認識グラフ（特殊化＋インデックス結合）は**有向非巡回グラフ**です。

## 6. 入力：遭遇と特徴ベクトル

- NRA は**生の画像を処理しません。** センサ（「目」）は NRA の外にあり、遭遇ごとに固定長の**特徴ベクトル**を出力します。カメラデモではこのベクトルは 64 個の数値です。
- **遭遇（encounter）：** 同じ実体を途切れずに追跡した観測。1 つの学習サンプル。
- **シーン（scene）：** 一緒に観測された遭遇の文脈。
- **未知はゼロではない：** `known_mask` がどの次元が測定されたかを示します。0 は「観測され、存在しない」を意味します。
- 遭遇レコードのフィールド：`observation_id`、`encounter_id`、`scene_id`、`timestamp`、`sensor_type`（v0.1 では `VISION`）、`schema_version`、`features`、`known_mask`。

## 7. 証拠と認識しきい値

各概念は自己完結した 1 つの**予測分布** `p_c(x)` を持ちます。連続次元には Normal-Inverse-Gamma に基づく Student-t、二値次元には Beta-Bernoulli の予測分布を使い、次元は条件付き独立と仮定します（明示的な仮定）。

**証拠**とは、概念が背景に比べて観測をどれだけよく説明するか（対数尤度比）です：

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : 観測で既知の次元
p_c : 概念の正準予測分布
p_0 : クエリのスナップショットにおける BACKGROUND の分布
```

平たく言えば、ノードは次の問いに答えます：*「これらの数値は、どの概念にも属さない普通の画像と比べて、自分の平均とばらつきに明らかによく合っているか？」*

| 性質 | 説明 |
|---|---|
| 経路非依存 | どの経路で概念に到達しても証拠は同じ |
| 認識しきい値 `T_tanı` | 証拠の大きさと十分性は別物。しきい値は実験で較正し、ゼロで十分とは仮定しない。コードでは `T_recog`、既定値 6.0 nat |
| スナップショット | 1 つのクエリはグラフとモデルの単一のスナップショット上で動き、更新はクエリ終了後に適用される |

## 8. メッセージ交換：隣接ノードとだけ、内容でルーティング

- メッセージは論理的なもので、v0.1 では**イベントキュー**で処理されます。シミュレーションは損失がなく決定的です。
- 無料で無制限のチャネルは仮定しません。各メッセージの経路は定義され、**コストが数えられます**。中継 1 回が 1 ホップです。
- `RECOGNIZE` メッセージには**宛先アドレスがありません**（`destination_id` は空でもよい）。内容でルーティングされます。

ヘッダフィールド：`query_id`、`message_id`、`branch_id`、`message_type`、`source_id`（クエリを開始した集約ノード）、`destination_id`（認識メッセージでは `null` 可）、`ttl`（残りの深さ）、`priority`、`schema_version`、`graph_version`、`payload`。

| メッセージ種別（v0.1） | 方向 | 役割 |
|---|---|---|
| `RECOGNIZE` | 親 → 子 | ノード自身の証拠と子の上界を要求 |
| `REPORT` | ノード → 集約者 | ID、種類、証拠、意味的な親、子エントリの上界 |
| `EXPAND` | 集約者 → ノード | 次のレベルで展開する子 |
| `ALREADY_VISITED` | ノード → 送信者 | 同じクエリの 2 回目の到着への簡潔な応答 |
| `EVALUATE` | 集約者 → 祖先 | 最良候補のまだ評価されていない意味的祖先に証拠を要求 |
| `CONFIRM` | 集約者 → 所有ノードとその祖先 | 学習更新を通知 |
| `PROTOTYPE_UPDATE` | ノード → 親 | 新しいエンベロープを公開（OSPF LSA に類似） |
| `NEIGHBOR_HELLO` | 隣接ノード間 | 予約済み。v0.1 では未使用 |
| `RECALL_ASSOCIATIONS`、`RECALL_EPISODES` | 概念から | 連想とエピソードの想起 |

| クエリ状態 | 意味 |
|---|---|
| `COMPLETED` | 枝刈りされなかった枝がすべて展開された |
| `PARTIAL_TTL` | 枝刈りされなかった枝が TTL 切れで展開できなかった |
| `PARTIAL_BUDGET` | 枝刈りされなかった枝が予算切れで展開できなかった |
| `NO_MATCH` | どの概念も認識しきい値を超えられないことが上界で示された（「これは知りません」） |

> TTL や予算切れで終わった探索は**成功した探索ではありません。**

## 9. エンベロープと安全な上界

各ノードは、サブネット内のすべての概念の予測パラメータを**次元ごとに覆う**エンベロープを公開します（連続次元ではパラメータの箱、二値次元では確率区間）。誕生時の事前分布に由来するパラメータも含まれます。

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

必須の性質:   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
（T_u: u のサブネット内のすべての概念）
```

| 規則 | 説明 |
|---|---|
| 安全が最優先 | **緩くても安全**な上界は受け入れ、**厳しくても安全でない**上界は受け入れない |
| 原子性 | モデル更新とそれに必要なエンベロープの変更は同じバージョンで適用する。古いエンベロープで厳密性を主張しない |
| 広告 | エンベロープが広がると、ノードはすべての親に `PROTOTYPE_UPDATE` を送る。これらのメッセージもコストに数える |
| テーブル容量 | どのテーブルも `index_capacity` 件を超えない。超えたらエンベロープ総増加が最小になるようにエントリをグループ化し `INDEX` ノードの下に置く（R 木に類似、Guttman の二次分割） |

> **なぜ「正しい概念を見落とさない」のか？** 上界は、サブネット内のどの概念も超えられない値です。上界がしきい値を下回るなら、その枝のどの概念もしきい値を超えられません。したがって、その枝を展開しなくても結果は変わりません。ネットワークでの対応：経路集約が宛先を含まないなら、パケットはその方向へ送られません。

## 10. 認識の流れと枝刈り

1. `ENTRY` が遭遇を受け取り、`BACKGROUND` にスナップショット（既知の各次元の `log p_0(x_k)` と `N`）を要求します。
2. `ENTRY` がクエリを開き、入口テーブルの各エントリの上界を計算します。これが最初のレベルです。最良の証拠 `S_best` は最初は未定義です。
3. 各レベルで：集約者が枝刈り規則と予算を適用します。展開する各ノードへ親から `RECOGNIZE` が送られます（TTL が 1 減る）。ノードが既にそのクエリを受け取っていれば `ALREADY_VISITED` を返し、そうでなければ（概念であれば）自身の証拠を計算し、テーブルの各エントリの上界を計算して、集約者に `REPORT` を送ります。そのレベルの報告がすべて届くと、集約者は `S_best` を更新し、展開する子を `EXPAND` で通知します。
4. 展開する枝がなくなったら結果を選びます。

**枝刈り規則：**

```text
枝 u を刈る  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : クエリ全体でその時点までに計算された最高の概念証拠
s_min  : 分離マージン（近い競合候補を守る）
```

この規則により、勝者との差が `s_min` 以内になりうる**すべての競合候補が漏れなく評価されます**。探索の出力は完全な順位ではなく、**最良候補と近い競合候補の集合**です。ノードが知っている `S_best` は古いかもしれませんが、古い値は枝刈りを減らすだけで安全性を損ないません。

### 認識フロー図

```mermaid
flowchart TD
    A["目：画像 → 特徴ベクトル（64 個の数値）"] --> B["ENTRY：クエリを開き、BACKGROUND のスナップショットを取得"]
    B --> C["入口テーブルの各エントリについてエンベロープから上界 U を計算"]
    C --> D{"U < max(T_tanı, S_best − s_min)?"}
    D -- "はい" --> E["枝を刈る：このサブネットにしきい値を超えうる概念はない"]
    D -- "いいえ" --> F{"TTL または予算は残っているか？"}
    F -- "いいえ" --> G["枝を展開できず：クエリは PARTIAL_TTL / PARTIAL_BUDGET"]
    F -- "はい" --> H["RECOGNIZE：ノードが自身の証拠と子の上界を REPORT"]
    H --> I["集約者が S_best を更新し、展開する子を EXPAND で通知"]
    I --> D
    E --> J{"展開する枝は残っているか？"}
    I --> J
    J -- "いいえ" --> K{"最良の証拠 ≥ T_tanı?"}
    K -- "はい" --> L["結果：認識された概念 + 近い競合候補 + 経路"]
    K -- "いいえ" --> M["NO_MATCH：「これは知りません」"]
    L --> N["高速学習：所有ノードと祖先のカウンタを更新"]
    M --> O["観測を ENTRY プールへ：候補概念の供給源"]
```

| 探索モード | 条件 | 期待される結果 |
|---|---|---|
| 厳密 | 予算無制限、エンベロープが安全 | 全探索と同じ最良候補 |
| 予算付き | 予算が有限 | コストは低いが、見落としがありうる |

概念の見落としは**部分探索でのみ**起こりえます。

## 11. 結果の選択と「これは知りません」

1. **最良候補**（`best_evidence_concept`）：証拠が最も高い概念。
2. **祖先の評価：** 最良候補のまだ評価されていない意味的祖先の証拠を `EVALUATE` で要求。
3. **適格な祖先：** 証拠が `T_tanı` と `E(b, x) − δ_iniş` の両方を超える祖先。
4. **報告される概念**（`reported_concept`）：適格なもののうち最も一般的なもの。複数あれば決定的な順序で選ぶ（まず証拠、次に確認済み遭遇数、次に小さい ID）。
5. **競合候補：** 最良候補の祖先でも子孫でもなく、証拠が `max(T_tanı, E(b, x) − s_min)` を超える概念。
6. **正準の所有ノード：** その遭遇が計上される唯一のノード。

仕様の例：`E(A) = 5.00`、`E(B) = 5.06`、`δ_iniş = 0.20` で B が A の子なら、最良候補は B、報告される概念は A です。

結果出力には `best_evidence_concept`、`reported_concept`、`reported_alternatives`、`canonical_owner`、`evidence_score`、`rivals`、`execution_path`、`valid_semantic_paths`、`status` が含まれます。クエリがどのノードを通ったか、最も近い競合候補はどれかが記録されるため、判断を `traceroute` のように追跡できます。

> **「これは知りません」はエラーではなく設計の一部です。** 訪問したどの概念も `T_tanı` を超えず、**かつ**展開されなかったすべての枝の上界が `T_tanı` を下回るとき、`NO_MATCH` が返されます。システムは観測を無理にどこかのクラスへ割り当てません。「知らない」と言えることは、新しい概念を学ぶ第一歩でもあります。認識されなかった観測は、候補概念の供給源となるプールに蓄積されます。

## 12. 二速の学習

| | 高速学習 | 構造の定着 |
|---|---|---|
| いつ | 遭遇のたび、クエリ終了後 | 別ステップ。カウンタによって起動 |
| 何が変わるか | 関係するノードのカウンタとエンベロープ | グラフ構造：誕生、統合、`INDEX` の構築、昇格 |
| 尺度 | — | 遭遇あたりの平均対数予測ゲイン `G` |
| コード | [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py)、[`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py)、[`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py)、[`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) |

### 12.1 高速学習：三領域規則

| 領域 | 条件 | 更新対象 | 遭遇の書き込み先 |
|---|---|---|---|
| 強 | 状態 `COMPLETED`、最良の証拠が `T_tanı` 超、競合なし | 正準の所有ノードとそのすべての意味的祖先 | 所有ノードのサンプル |
| 不確実 | 証拠は `T_tanı` 超だが、競合があるか探索が部分的 | 所有ノード（競合候補の最も特殊な共通祖先）とその祖先 | 所有ノードへ、「未解決」の印付きで |
| 説明不能 | 状態 `NO_MATCH` | どの概念も更新しない | `ENTRY` プール |

- **一度だけ数える：** 各遭遇には正準の所有ノードが 1 つだけあります。多重親のグラフでは、子孫に複数の経路で到達しても一度だけ数えます。
- 更新は**カウンタと和の更新**です。誤差逆伝播も重みの修正もありません。`BACKGROUND` は遭遇ごとに更新されます。
- **限界：** 外部からのフィードバックなしには、自信満々だが誤った認識をどの規則も検出できません。

### 12.2 構造の定着：単一の尺度

```text
G = (1/N) Σ_t [ log p_分離(x_t) − log p_単一(x_t) ]

G > δ_ayır                 → 分離した構造を優先
G < δ_birleş               → 統合した構造を優先
δ_birleş ≤ G ≤ δ_ayır      → 現在の構造を維持
```

共通の規則：**データの分離**（候補を作るデータと検証するデータを分け、ゲインは候補が作られた**後**に来た遭遇でのみ測る）、**影での評価**（候補は有効化まで本番グラフに入らず、どの応答にも影響しない）、**原子的な適用**（構造変化は不変条件を検証したのち、新しいグラフバージョンとして一度に適用）、**クールダウン**（構造操作の後、同じノードで逆の操作はしばらく行えない）。

### 12.3 新しい概念はどう生まれるか

論文の平易な説明：互いに似ているが認識されなかった観測がたまると**候補概念**ができます。この候補は新しい観測で**検証**され、本当に役立つとわかれば**恒久的なノード**になります。

仕様上の手順：

1. **プール。** あるノードが所有する遭遇はそのノードのサンプルに加えられます。どの概念も説明できない遭遇は `ENTRY` プールへ行きます。
2. **候補。** 定着の段階でプールを局所的にクラスタリングします。少なくとも `n_aday` 個の遭遇を含み、少なくとも 2 つの異なるシーンにまたがるクラスタが `CANDIDATE` として提案されます。候補の誕生事前分布は、その時点で生まれた親ノードの分布です。
3. **試用期間。** 候補の後に来た遭遇で混合ゲインを測ります：
   ```text
   G = (1/N) Σ_t [ log( π · p_候補(x_t) + (1 − π) · p_残り(x_t) ) − log p_A(x_t) ]
   ```
4. **有効化。** `N ≥ n_min` かつ `G > δ_ayır` なら、候補は次のグラフバージョンで子として有効化され、その遭遇の所有権が移ります。
5. **引退。** 試用期間が終わっても条件を満たさなければ、候補の ID は引退し、その遭遇はプールに戻ります。

> **最初の概念もこの方法で生まれます。手作業では作りません。** 分割は別の仕組みではなく、同じノードでの複数回の誕生です。

### 12.4 その他の構造操作

| 操作 | 概要 |
|---|---|
| **統合** | 競合し続ける 2 つの概念が、外観と文脈の両チャネルで同等なら統合する。遭遇の多い ID が残り、もう一方は `MERGED_INTO` になる |
| **`INDEX` の構築** | テーブルが `index_capacity` を超えたらエントリをグループ化する。目的は意味ではなく、厳しい上界 |
| **`INDEX` の昇格** | メンバーが予測可能な共通構造を共有していれば、`INDEX` は新しい概念に昇格する |

### 12.5 カメラデモでの名前付け

論文によれば、ユーザが物体に名前を付けて教えるモードでは、合成テストでの正解率が 33% から 88% に上がります。名前なしの自律的な学習はまだ弱いままです。この名前付け機能は、0.1.0 仕様の上に追加された 0.2 拡張によるものです（`docs/reports/v0.2-improvement-proposal.tr.md` と [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) を参照。フラグがオフのときの動作は 0.1.0 と同じ）。

## 13. 不変条件

仕様には 15 の不変条件があり、それぞれがシミュレーション内の自動チェックに対応します（[`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py)、`tests/test_invariants.py`）。アーキテクチャを最も直接的に定義するもの：

| 番号 | 不変条件 |
|---|---|
| INV-2 | 認識グラフは有向非巡回である |
| INV-3 | すべてのアクティブな概念へ `ENTRY` から少なくとも 1 つの経路がある |
| INV-4 | どのルーティングテーブルも `index_capacity` を超えない |
| INV-5 | すべてのスナップショットで `U_u(x) ≥ max E(c, x)`（エンベロープの安全性） |
| INV-9 | 厳密モードでは、刈られた枝は最良候補との差が `s_min` 以内の概念を含まない。`NO_MATCH` は上界で示されたときにのみ返される |
| INV-10 | `CANDIDATE` は本番グラフと認識応答に影響しない |
| INV-13 | どのノードも有限のローカルテーブル以外に概念目録を持たない。集約者は自分のクエリの状態だけを持つ |

全リストは英語ページ [Specification and Invariants](EN-Specification-and-Invariants) を参照。

## 14. パラメータ

既定値は `src/nra/config.py` の `Params` クラスにあります。これらの値は**開発用ワールドでのみ**選ばれ、テストの前に凍結されました。カメラデモは一部を独自の設定で変更します。

| パラメータ（仕様 / コード） | 役割 | 既定値 |
|---|---|---|
| `T_tanı` / `T_recog` | 認識しきい値 | 6.0（nat） |
| `s_min` | 分離マージン：近い競合候補の保護 | 1.5 |
| `δ_iniş` / `delta_descend` | 報告する特殊性の水準 | 1.0 |
| `δ_ayır` / `delta_split` | 新しい分離の受け入れしきい値 | 0.05 |
| `κ` / `kappa` | 誕生事前分布の擬似カウントの重み | 4.0 |
| `n_aday` / `n_candidate` | 候補を提案するための最小遭遇数 | 10 |
| `n_min` | 構造判断のための最小検証遭遇数 | 30 |
| `TTL` / `ttl` | クエリの深さ | 64 |
| `index_capacity` | ルーティングテーブルの上限 | 8 |
| `reservoir_quota` | ノードあたりのアクティブサンプル数 | 64 |
| `candidate_quota` | 同時に検証する候補数 | 8 |
| `episode_capacity` | 概念あたりのエピソード枠 | 20 |

## 15. コードマップ（`src/nra/`）

| モジュール | 役割 | 仕様 |
|---|---|---|
| [`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py) | ノード（`ConceptNode`、`IndexNode`、`EntryNode`、`Background`）、結合カウンタ、状態。ノード同士は ID でのみ参照し合う | §3–4 |
| [`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py) | ID の割り当てと ID ログ（`MERGED_INTO`、`RETIRED`、`PROMOTED_TO`） | §3.2 |
| [`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py) | 特徴スキーマと遭遇レコード | §2 |
| [`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py) | 十分統計量：個数、和、二乗和（整数カウンタ） | §3.3、§8.2 |
| [`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py) | 確率モデルと証拠（Student-t、Beta-Bernoulli、誕生事前分布） | §5 |
| [`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py) | メッセージヘッダとコストカウンタ | §6 |
| [`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py) | エンベロープと安全な上界の計算 | §7.2 |
| [`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py) | ルーティングテーブル、`INDEX` の構築、エンベロープの公開 | §7.2、§8.4、§9.4 |
| [`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py) | メッセージによる認識クエリ（`run_query`、`recognize`）と比較用の全探索（`exhaustive`） | §6–7 |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py) | 結果の選択とクエリ状態。同じ選択を全探索にも適用 | §7.5、§8.2 |
| [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | 高速学習：三領域規則、一度だけの計上、カウンタ更新 | §8 |
| [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py) | 誕生と分割：プール → 候補 → 試用期間 → 有効化／引退 | §9.2 |
| [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py) | 統合 | §9.3 |
| [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py) | `INDEX` の概念への昇格 | §9.5 |
| [`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py) | 構造変化の共通ヘルパー | §8–9 |
| [`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py) | アクティブサンプル（リザーバ）、保護された証拠の保管庫、エピソード記憶 | §10、§11.3 |
| [`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py) | 連想とエピソードの想起 | §11 |
| [`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) | 不変条件のチェック | §12 |
| [`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) | パラメータ、承認済み規則、実装上の選択、0.2 フラグ | §13、§17 |
| [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) | システム全体：認識＋高速学習＋定着＋想起。構造変化は段階的なコピー上で適用 | — |
| [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) | 0.2 の提案（フラグで有効化） | v0.2 草案 |
| [`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py)、[`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py)、[`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py)、[`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py)、[`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) | 合成ワールド、実験基盤、実験、測定、レポート表 | §15 |

詳しいコードガイドは英語ページ [Code Guide](EN-Code-Guide) を参照。

## 16. 測定された状況と限界

（詳細は [結果と限界](JA-Results-and-Limitations)。）

![図 10：事前構築した 10,000 概念のネットワークで、クエリあたりに訪問した平均ノード数。](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-10-visits.ja.png)

*図 10：事前構築した 10,000 概念のネットワークで、クエリあたりに訪問した平均ノード数（図中のラベルはトルコ語）。*

| 項目 | 状況 |
|---|---|
| ルーティングの正しさ | テストした **6,100 件すべて**のクエリで、NRA は全探索と同じ認識結果を返した |
| 訪問コスト | 10,000 概念の事前構築ネットワークでクエリあたり平均 **642** ノード。より厳しい要約を使う実験系では **131** |
| 名前付き教示 | 合成テストで正解率 **33% → 88%** |
| 名前なし学習 | 約 **40%**（100 カテゴリ）、**7%**（1,000 カテゴリ）：まだ弱い |
| スケーラビリティ | 訪問数は概念数とほぼ同じ割合で増える。目標の劣線形増加は本体系では**まだ達成されていない** |
| 優位性 | NRA が既存手法より優れていることは**示されていない** |

> **要点**
>
> - 「分散型」が現在表すのは**ハードウェアではなくアーキテクチャ**です。ノードは 1 台のコンピュータ上の 1 つのプログラム内で動くシミュレーションの一部であり、分散しているのは意思決定の仕方です。
> - エンベロープが安全である限り、枝刈りは正しい概念を見落としません。見落としは予算付き、または TTL が尽きた部分探索でのみ起こりえます。
> - 使われている部品の多くはそれ自体新しいものではありません。試みているのは、それらを 1 つの分散型アーキテクチャの中で一緒に動かすことです。

## 関連ページ

- [NRA と人工ニューラルネットワーク](JA-NRA-vs-Neural-Networks)
- [はじめに](JA-Getting-Started)
- [結果と限界](JA-Results-and-Limitations)
- 英語ページ：[Networking Primer](EN-Networking-Primer)、[Brain and Routing Analogy](EN-Brain-and-Routing-Analogy)、[Vision Eye and Memory](EN-Vision-Eye-and-Memory)、[Glossary](EN-Glossary)
- [ホーム](JA-Home)
