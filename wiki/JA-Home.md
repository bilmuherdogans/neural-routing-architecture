🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · **日本語**

# NRA —— ニューラル・ルーティング・アーキテクチャ（日本語 Wiki）

NRA（Neural Routing Architecture、ニューラル・ルーティング・アーキテクチャ）は、コンピュータネットワークの分散型ルーティングの考え方を学習に持ち込む研究用プロトタイプです。各概念は識別子（ID）を持つノードです。ノードは隣接ノードとだけ通信し、「安全な上界」の要約（エンベロープ、envelope）を公開します。観測はパケットのようにホップごとに、それが属する概念へとルーティングされます。適切な概念がなければ、システムは **「これは知りません」** と答えます。この Wiki では、プロジェクトの概念、コード、実験、現在の状況を説明します。

> **状況：** 研究用プロトタイプ（TRL 3）。テストでは、ルーティングは全探索と同じ結果を返しています。学習の質で既存手法を上回ることは**示されていません**。詳細は [結果と限界](JA-Results-and-Limitations) を参照してください。

## 中心となる考え方

- **概念＝ノード。** 各概念は 1 つのノードに対応し、その ID は意味を持たない恒久的な番号です。名前（例：「カップ」）は ID に付けられたラベルにすぎません。
- **隣接ノードとだけ通信。** 中央の概念テーブルは存在しません。各ノードは自分の子ノードだけを含む有限のローカルルーティングテーブルを持ちます。
- **内容によるルーティング。** 認識メッセージには宛先アドレスがなく、観測の内容に従ってホップごとに転送されます。
- **エンベロープと安全な上界。** 各ノードは、そのサブネット内のどの概念の証拠スコアもそれを超えないことが保証された上界を公開します。上界が認識しきい値を下回れば、その枝には入りません。この枝刈りは**正しい概念を見落としません**。
- **「これは知りません」は設計の一部。** 観測を無理にどこかのクラスへ割り当てることはしません。認識されなかった観測は蓄積され、候補概念の供給源になります。
- **二速の学習。** 遭遇のたびに関係するノードのカウンタだけを更新します（誤差逆伝播はありません）。新しい概念の誕生などの構造変化は別段階で行われ、後続の独立したデータで検証されます。システム全体を再学習することはありません。

## 一目でわかる対応：コンピュータネットワークと NRA

![ネットワークではアドレスが、心では内容が行き先を決める](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.ja.png)

*ネットワークではアドレスが、心では内容が行き先を決める（図中のラベルはトルコ語）。*

| コンピュータネットワーク | NRA |
|---|---|
| ルータ | 概念ノード |
| 経路集約（ルートサマリ） | エンベロープ（安全な上界） |
| OSPF LSA | 親ノードへの要約の広告 |
| TTL | 深さの上限 |
| ICMP「宛先到達不能」 | 「これは知りません」 |
| `traceroute` | 判断の痕跡（トレース） |

## 現状の率直なまとめ

| 項目 | 現状 |
|---|---|
| 成熟度 | 研究用プロトタイプ、技術成熟度 **TRL 3**。製品ではありません |
| ルーティングの正しさ | テストした **6,100** 件のクエリすべてで、NRA は全探索と同じ認識結果を返した |
| 訪問コスト | 事前構築した 10,000 概念のグラフで、クエリ 1 件あたり平均 **642** ノードを訪問。より厳しい要約を使う実験系では **131** |
| 名前付き教示 | 合成テストで正解率が **33% → 88%**（1 回の実行） |
| 名前なし学習 | まだ弱い：100 カテゴリで約 **40%**、1,000 カテゴリで約 **7%** |
| 既存手法との比較 | COBWEB/CLASSIT や HNSW より優れていることは**示されていない** |
| スケーラビリティ | 訪問数は概念数とほぼ同じ割合で増加。目標とする劣線形の増加は本体系では**まだ達成されておらず**、未解決の課題 |

「分散型」という言葉が現在表しているのは**ハードウェアではなくアーキテクチャ**です。すべてのノードは、1 台のコンピュータ上の 1 つのプログラム内で動くシミュレーションの一部です。

## ページ一覧

**日本語ページ**

1. [アーキテクチャ](JA-Architecture)：ノード、エンベロープ、認識、二速の学習、候補概念
2. [NRA と人工ニューラルネットワーク](JA-NRA-vs-Neural-Networks)：知識の置き場所、学習の仕方、追跡可能性、ResNet-50 の「目」
3. [はじめに](JA-Getting-Started)：インストール、テスト、カメラデモの起動、最初の教示
4. [結果と限界](JA-Results-and-Limitations)：主な結果、比較の判定、限界、未解決の問い、次のステップ

**以下のトピックは英語版のみです**

- [Networking Primer](EN-Networking-Primer)（ネットワークの基礎、英語）
- [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy)（脳とルーティングのたとえ、英語）
- [Vision Eye and Memory](EN-Vision-Eye-and-Memory)（目・ResNet・記憶、英語）
- [Use Cases](EN-Use-Cases)（利用分野、英語）
- [Webcam Demo Guide](EN-Webcam-Demo-Guide)（カメラデモの完全ガイド、英語）
- [Code Guide](EN-Code-Guide)（コードガイド、英語）
- [Reproducing Experiments](EN-Reproducing-Experiments)（実験の再現、英語）
- [Specification and Invariants](EN-Specification-and-Invariants)（仕様と不変条件、英語）
- [Results and Evaluation](EN-Results-and-Evaluation)、[Status and Limitations](EN-Status-and-Limitations)（結果と現状の詳細版、英語）
- [Roadmap and Contributing](EN-Roadmap-and-Contributing)（ロードマップと貢献、英語）
- [Glossary](EN-Glossary)、[FAQ](EN-FAQ)、[References](EN-References)（用語集・よくある質問・参考文献、英語）

## 論文

この Wiki の概念ページは、[Celsus Hub で公開されたトルコ語の論文](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c) をドキュメント形式に移したものです：*"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"*（「コンピュータネットワークのルーティングの論理による学習：ニューラル・ルーティング・アーキテクチャ（NRA）」）。

## ライセンス

コードは [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE)、ドキュメントは [CC BY-NC-SA 4.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE-docs) でライセンスされています。**商用利用は許可されていません。**
