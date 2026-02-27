# 設定リファレンス

[← README に戻る](../README.md)

---

## 目次

- [設定ファイルの概要](#設定ファイルの概要)
- [グローバル設定](#グローバル設定)
- [サーバー設定](#サーバー設定)
- [ログ設定](#ログ設定)
- [シークレット管理](#シークレット管理)
- [環境変数によるオーバーライド](#環境変数によるオーバーライド)
- [設定の優先順位](#設定の優先順位)

---

## 設定ファイルの概要

ArcFlow は `arcflow.config.yml` を設定ファイルとして使用します。`arcflow init` で生成されるデフォルト設定:

```yaml
# arcflow.config.yml
project:
  name: my-project
  version: "1.0"

server:
  host: 0.0.0.0
  port: 3200

engine:
  max_parallel: 4
  default_timeout: 30m

log:
  level: info
  format: text

secrets:
  provider: file
  path: .arcflow/secrets.enc
```

## グローバル設定

### `project`

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `name` | `string` | ディレクトリ名 | プロジェクト名 |
| `version` | `string` | `"1.0"` | 設定ファイルのバージョン |

### `engine`

ワークフロー実行エンジンの設定です。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `max_parallel` | `int` | `4` | 同時実行する最大ステップ数 |
| `default_timeout` | `duration` | `30m` | ステップのデフォルトタイムアウト |
| `retry_policy` | `object` | *(下記参照)* | デフォルトのリトライポリシー |
| `artifact_dir` | `string` | `.arcflow/artifacts` | 成果物の保存先 |
| `temp_dir` | `string` | `/tmp/arcflow` | 一時ファイルの保存先 |

#### `engine.retry_policy`

```yaml
engine:
  retry_policy:
    max_attempts: 3
    delay: 10s
    backoff: exponential   # linear | exponential | fixed
    max_delay: 5m
```

```mermaid
sequenceDiagram
    participant E as Engine
    participant S as Step

    E->>S: 実行 (1回目)
    S--xE: 失敗
    Note over E: 10s 待機
    E->>S: リトライ (2回目)
    S--xE: 失敗
    Note over E: 20s 待機 (exponential)
    E->>S: リトライ (3回目)
    S-->>E: 成功 ✓
```

## サーバー設定

### `server`

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `host` | `string` | `0.0.0.0` | バインドするホスト |
| `port` | `int` | `3200` | リッスンポート |
| `cors_origins` | `string[]` | `["*"]` | CORS 許可オリジン |
| `tls.enabled` | `bool` | `false` | TLS を有効化 |
| `tls.cert_file` | `string` | — | 証明書ファイルパス |
| `tls.key_file` | `string` | — | 秘密鍵ファイルパス |
| `auth.enabled` | `bool` | `false` | API 認証を有効化 |
| `auth.token` | `string` | — | Bearer トークン |

> [!WARNING]
> 本番環境では `cors_origins` を明示的に指定し、`auth.enabled: true` を設定してください。

### 本番環境向け設定例

```yaml
server:
  host: 0.0.0.0
  port: 443
  cors_origins:
    - "https://dashboard.example.com"
  tls:
    enabled: true
    cert_file: /etc/ssl/arcflow/cert.pem
    key_file: /etc/ssl/arcflow/key.pem
  auth:
    enabled: true
    token: ${secrets.API_TOKEN}
```

## ログ設定

### `log`

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `level` | `string` | `info` | ログレベル (`debug`, `info`, `warn`, `error`) |
| `format` | `string` | `text` | 出力形式 (`text`, `json`) |
| `file` | `string` | — | ログファイルパス (省略時は標準出力) |
| `max_size` | `string` | `100MB` | ログローテーションのサイズ上限 |
| `max_age` | `duration` | `30d` | ログの保持期間 |

ログレベルの対応:

```mermaid
graph LR
    D["debug"] --> I["info"] --> W["warn"] --> E["error"]

    style D fill:#636e72,stroke:#636e72,color:#fff
    style I fill:#0984e3,stroke:#0984e3,color:#fff
    style W fill:#d29922,stroke:#d29922,color:#fff
    style E fill:#e74c3c,stroke:#e74c3c,color:#fff
```

> `info` を指定した場合、`info`, `warn`, `error` が出力されます。

## シークレット管理

ArcFlow は設定値やワークフロー内で `${secrets.KEY_NAME}` 構文を使って機密情報を参照できます。

### プロバイダ

| プロバイダ | `secrets.provider` | 説明 |
|---|---|---|
| ファイル (デフォルト) | `file` | ローカルの暗号化ファイルに保存 |
| 環境変数 | `env` | `ARCFLOW_SECRET_*` 環境変数から取得 |
| AWS Secrets Manager | `aws_sm` | AWS Secrets Manager を使用 |
| HashiCorp Vault | `vault` | Vault サーバーから取得 |

#### ファイルプロバイダの使い方

```bash
# シークレットを追加
arcflow secret set DB_HOST "db.example.com"

# シークレットを確認 (値はマスクされます)
arcflow secret list
```

```
NAME            SET AT                  SOURCE
DB_HOST         2026-02-15 10:30:00     file
SLACK_WEBHOOK   2026-02-14 09:00:00     file
API_TOKEN       2026-02-10 14:22:00     env
```

> [!CAUTION]
> `.arcflow/secrets.enc` を Git リポジトリにコミットしないでください。`arcflow init` は自動で `.gitignore` に追加しますが、念のため確認してください。

## 環境変数によるオーバーライド

すべての設定は `ARCFLOW_` プレフィックス付きの環境変数でオーバーライドできます。ネストされたキーはアンダースコアで区切ります。

| 設定キー | 環境変数 |
|---|---|
| `server.port` | `ARCFLOW_SERVER_PORT` |
| `engine.max_parallel` | `ARCFLOW_ENGINE_MAX_PARALLEL` |
| `log.level` | `ARCFLOW_LOG_LEVEL` |

```bash
# 例: ログレベルを debug に変更して実行
ARCFLOW_LOG_LEVEL=debug arcflow run my-workflow
```

## 設定の優先順位

設定値は以下の優先順位で解決されます (上位が優先):

```mermaid
graph TD
    A["1. コマンドラインフラグ"] --> B["2. 環境変数"]
    B --> C["3. プロジェクト設定ファイル<br/>arcflow.config.yml"]
    C --> D["4. ユーザー設定<br/>~/.arcflow/config.yml"]
    D --> E["5. デフォルト値"]

    style A fill:#e74c3c,stroke:#e74c3c,color:#fff
    style B fill:#d29922,stroke:#d29922,color:#fff
    style C fill:#0984e3,stroke:#0984e3,color:#fff
    style D fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style E fill:#636e72,stroke:#636e72,color:#fff
```

---

次のステップ: [API リファレンス →](api-reference.md)
