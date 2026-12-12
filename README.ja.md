[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md) · [Kurmancî](README.ku.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

# NextRole

[ワークフローとアルゴリズム（英語）](docs/WORKFLOW.md)

**NextLifeモジュール.**

![NextRole · NextLifeモジュール](assets/module-cover.webp)

## NextLifeにおける役割

誰が何を、どの範囲で行うことを許されているかを定める。

### 適用範囲と保護措置

権限は明示されたリソースと操作に限られ、期限切れや取り消しとなる場合がある。必要に応じて、作成者、審査者、承認者を分ける。

![NextRole · モジュール関連図](assets/module-relationships.shared.svg)

*図は設計上の関係を示すもので、連携の稼働を示すものではありません。*

## 関連モジュール

- [NextApproval](https://github.com/human-centered-computing/nextapproval/blob/main/README.ja.md) · 審査対象となったプロジェクトの改訂版について、権限を持つ人の決定を記録する。
- [NextAI](https://github.com/human-centered-computing/nextai/blob/main/README.ja.md) · モデルとツールを提供する共通基盤。処理の実行前に、権限と必要な承認を確認する。
- [NextLog](https://github.com/human-centered-computing/nextlog/blob/main/README.ja.md) · 認められた運用・セキュリティ上のイベントを記録する。ログは人への利益を証明するものではない。
- [NextEthics](https://github.com/human-centered-computing/nextethics/blob/main/README.ja.md) · 権限を持つ人が定めた倫理規則と保護措置を文書化する。

[英語の詳細な参照 README](README.md)
