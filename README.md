<p align="center">
  <img src="docs/assets/logo.svg" alt="ArcFlow Logo" width="280">
</p>

<h3 align="center">ワークフローを、コードで定義する。</h3>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/version-2.4.0-6C5CE7?style=flat-square" alt="Version"></a>
  <a href="#"><img src="https://img.shields.io/badge/license-Apache_2.0-00B894?style=flat-square" alt="License"></a>
  <a href="#"><img src="https://img.shields.io/badge/build-passing-27c93f?style=flat-square" alt="Build"></a>
  <a href="#"><img src="https://img.shields.io/badge/coverage-94%25-58a6ff?style=flat-square" alt="Coverage"></a>
</p>

<p align="center">
  <a href="docs/installation.md">インストール</a> ·
  <a href="docs/getting-started.md">はじめに</a> ·
  <a href="docs/configuration.md">設定リファレンス</a> ·
  <a href="docs/api-reference.md">API</a> ·
  <a href="docs/faq.md">FAQ</a>
</p>

---

## ArcFlow とは

**ArcFlow** は、データパイプラインやデプロイ、定期バッチなどのワークフローを **YAML + CLI** で定義・実行・監視できるオープンソースの自動化プラットフォームです。

<p align="center">
  <img src="docs/assets/screenshot-dashboard.svg" alt="ArcFlow Dashboard" width="600">
</p>

### 主な特徴

| 機能 | 説明 |
|---|---|
| **YAML ワークフロー定義** | 宣言的にステップ・依存関係・リトライ戦略を記述 |
| **40+ ビルトインコネクタ** | PostgreSQL, Redis, S3, Slack, GitHub Actions 等 |
| **並列実行エンジン** | DAG ベースのスケジューリングで最大並列度を自動計算 |
| **Web ダッシュボード** | リアルタイムログ・実行履歴・メトリクスを可視化 |
| **プラグインシステム** | Python / TypeScript でカスタムステップを作成可能 |

### アーキテクチャ

```mermaid
graph LR
    subgraph Client
        CLI[ArcFlow CLI]
        UI[Web Dashboard]
    end
    subgraph Core
        API[API Server]
        SCH[Scheduler]
        EXE[Execution Engine]
    end
    subgraph Storage
        DB[(PostgreSQL)]
        Q[(Redis Queue)]
        FS[(Artifact Store)]
    end

    CLI --> API
    UI --> API
    API --> SCH
    SCH --> Q
    Q --> EXE
    EXE --> DB
    EXE --> FS
    API --> DB

    style CLI fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style UI fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style API fill:#00B894,stroke:#00B894,color:#fff
    style SCH fill:#00B894,stroke:#00B894,color:#fff
    style EXE fill:#00B894,stroke:#00B894,color:#fff
    style DB fill:#0984e3,stroke:#0984e3,color:#fff
    style Q fill:#0984e3,stroke:#0984e3,color:#fff
    style FS fill:#0984e3,stroke:#0984e3,color:#fff
```

## クイックスタート

### 1. インストール

```bash
# Homebrew (macOS / Linux)
brew install arcflow/tap/arcflow

# npm
npm install -g @arcflow/cli

# Docker
docker pull ghcr.io/arcflow/arcflow:latest
```

> [!TIP]
> 詳しいインストール手順は [インストールガイド](docs/installation.md) を参照してください。

### 2. プロジェクトを初期化

```bash
arcflow init my-project
cd my-project
```

### 3. ワークフローを定義

`workflows/hello.yml` が自動生成されます:

```yaml
name: hello-world
description: はじめてのワークフロー

steps:
  - id: greet
    run: echo "Hello from ArcFlow!"

  - id: timestamp
    run: date -u "+%Y-%m-%d %H:%M:%S UTC"
    depends_on: [greet]
```

### 4. 実行

```bash
arcflow run hello-world
```

```
✓ Step greet completed (0.2s)
✓ Step timestamp completed (0.1s)

Workflow hello-world completed successfully in 0.3s
```

> [!NOTE]
> より実践的な例は [はじめにガイド](docs/getting-started.md) で解説しています。

## ドキュメント

| ドキュメント | 内容 |
|---|---|
| [インストールガイド](docs/installation.md) | 各 OS・環境ごとのインストール方法、システム要件 |
| [はじめに](docs/getting-started.md) | チュートリアル形式で基本的な使い方を学ぶ |
| [設定リファレンス](docs/configuration.md) | `arcflow.config.yml` の全設定項目を網羅 |
| [API リファレンス](docs/api-reference.md) | REST API のエンドポイント一覧と使用例 |
| [FAQ](docs/faq.md) | よくある質問とトラブルシューティング |

## コントリビュート

コントリビュートを歓迎します! 詳しくは [CONTRIBUTING.md](CONTRIBUTING.md) をお読みください。

```bash
# 開発環境のセットアップ
git clone https://github.com/arcflow/arcflow.git
cd arcflow
make dev-setup
make test
```

## ライセンス

ArcFlow は [Apache License 2.0](LICENSE) の下で公開されています。

---

<p align="center">
  Made with ☕ by the ArcFlow Team
</p>
