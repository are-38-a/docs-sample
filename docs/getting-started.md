# はじめに

[← README に戻る](../README.md)

---

## 目次

- [プロジェクトの初期化](#プロジェクトの初期化)
- [ワークフローの基本](#ワークフローの基本)
- [ステップの依存関係](#ステップの依存関係)
- [コネクタを使う](#コネクタを使う)
- [スケジュール実行](#スケジュール実行)
- [ダッシュボードで監視する](#ダッシュボードで監視する)

---

## プロジェクトの初期化

```bash
arcflow init my-project
cd my-project
```

以下のディレクトリ構造が生成されます:

```
my-project/
├── arcflow.config.yml    # プロジェクト設定
├── workflows/
│   └── hello.yml         # サンプルワークフロー
├── plugins/              # カスタムプラグイン
└── .arcflow/
    └── secrets.enc       # 暗号化されたシークレット
```

## ワークフローの基本

ワークフローは YAML で定義します。各ワークフローは 1 つ以上の**ステップ**で構成されます。

```yaml
# workflows/build-and-test.yml
name: build-and-test
description: アプリのビルドとテストを実行する

env:
  NODE_ENV: test

steps:
  - id: install
    run: npm ci

  - id: lint
    run: npm run lint
    depends_on: [install]

  - id: test
    run: npm test
    depends_on: [install]
    retry:
      max_attempts: 3
      delay: 5s

  - id: build
    run: npm run build
    depends_on: [lint, test]
```

### ステップの主要プロパティ

| プロパティ | 型 | 必須 | 説明 |
|---|---|---|---|
| `id` | `string` | **Yes** | ステップの一意な識別子 |
| `run` | `string` | **Yes** | 実行するコマンド |
| `depends_on` | `string[]` | No | 依存する先行ステップの ID |
| `retry` | `object` | No | リトライ戦略 |
| `timeout` | `duration` | No | タイムアウト (デフォルト: `30m`) |
| `condition` | `string` | No | 実行条件の式 |
| `env` | `map` | No | ステップ固有の環境変数 |

## ステップの依存関係

ArcFlow は依存関係を DAG (有向非巡回グラフ) として解決し、可能な限り並列実行します。

上記の `build-and-test` ワークフローの実行フローは次のようになります:

```mermaid
graph TD
    A[install] --> B[lint]
    A --> C[test]
    B --> D[build]
    C --> D

    style A fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style B fill:#0984e3,stroke:#0984e3,color:#fff
    style C fill:#0984e3,stroke:#0984e3,color:#fff
    style D fill:#00B894,stroke:#00B894,color:#fff
```

> `lint` と `test` は `install` 完了後に**並列で**実行されます。`build` は両方の完了を待ちます。

## コネクタを使う

コネクタを使うと、外部サービスとの連携をステップ内で簡潔に記述できます。

```yaml
# workflows/data-pipeline.yml
name: data-pipeline
description: 日次のデータパイプライン

connections:
  - id: warehouse
    type: postgresql
    config:
      host: ${secrets.DB_HOST}
      port: 5432
      database: analytics

  - id: notify
    type: slack
    config:
      webhook_url: ${secrets.SLACK_WEBHOOK}

steps:
  - id: extract
    connector: warehouse
    action: query
    params:
      sql: |
        SELECT * FROM events
        WHERE created_at >= CURRENT_DATE - INTERVAL '1 day'
      output: /tmp/events.csv

  - id: transform
    run: python scripts/transform.py /tmp/events.csv
    depends_on: [extract]

  - id: load
    connector: warehouse
    action: execute
    params:
      sql_file: sql/upsert_daily_summary.sql
    depends_on: [transform]

  - id: report
    connector: notify
    action: send
    params:
      channel: "#data-team"
      message: "日次パイプライン完了: ${steps.load.duration}"
    depends_on: [load]
```

### データパイプラインの流れ

```mermaid
flowchart LR
    subgraph Sources["データソース"]
        PG[(PostgreSQL)]
    end
    subgraph ArcFlow
        E["extract"]
        T["transform"]
        L["load"]
    end
    subgraph Notify["通知"]
        SL[Slack]
    end

    PG --> E --> T --> L --> SL
    L --> PG

    style E fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style T fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style L fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style PG fill:#0984e3,stroke:#0984e3,color:#fff
    style SL fill:#00B894,stroke:#00B894,color:#fff
```

<details>
<summary>利用可能なコネクタ一覧</summary>

| コネクタ | タイプ | 対応アクション |
|---|---|---|
| PostgreSQL | `postgresql` | `query`, `execute` |
| MySQL | `mysql` | `query`, `execute` |
| Redis | `redis` | `get`, `set`, `publish` |
| Amazon S3 | `s3` | `upload`, `download`, `list` |
| Slack | `slack` | `send` |
| GitHub | `github` | `create_issue`, `comment`, `trigger_workflow` |
| HTTP | `http` | `request` |
| SMTP | `smtp` | `send_email` |

</details>

## スケジュール実行

`schedule` フィールドで cron 式を指定すると、定期実行が有効になります。

```yaml
name: nightly-backup
schedule: "0 2 * * *"   # 毎日 AM 2:00 (UTC)

steps:
  - id: dump
    run: pg_dump $DATABASE_URL > /backups/$(date +%Y%m%d).sql

  - id: upload
    connector: s3
    action: upload
    params:
      bucket: my-backups
      key: "db/$(date +%Y%m%d).sql"
      file: "/backups/$(date +%Y%m%d).sql"
    depends_on: [dump]
```

スケジュール管理コマンド:

```bash
# スケジュール一覧
arcflow schedule list

# 手動でトリガー
arcflow run nightly-backup

# 一時停止
arcflow schedule pause nightly-backup

# 再開
arcflow schedule resume nightly-backup
```

> [!NOTE]
> スケジュール実行には `arcflow server` が稼働している必要があります。

## ダッシュボードで監視する

Web ダッシュボードを起動して、ワークフローの実行状況をリアルタイムに監視できます。

```bash
# サーバーとダッシュボードを起動
arcflow server start

# ブラウザで開く (デフォルト: http://localhost:3200)
arcflow dashboard
```

ダッシュボードでできること:

- [x] ワークフロー実行のリアルタイムログ表示
- [x] 実行履歴とパフォーマンスの可視化
- [x] ステップごとの所要時間分析
- [x] 失敗時の詳細なエラーログ
- [ ] アラートルールの設定 *(v2.5 で対応予定)*
- [ ] チームでの共有ダッシュボード *(v3.0 で対応予定)*

---

次のステップ: [設定リファレンス →](configuration.md)
