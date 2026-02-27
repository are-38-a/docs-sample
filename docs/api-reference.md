# API リファレンス

[← README に戻る](../README.md)

---

## 目次

- [概要](#概要)
- [認証](#認証)
- [エンドポイント一覧](#エンドポイント一覧)
  - [Workflows](#workflows)
  - [Runs](#runs)
  - [Schedules](#schedules)
  - [Health](#health)
- [エラーレスポンス](#エラーレスポンス)
- [ページネーション](#ページネーション)

---

## 概要

ArcFlow Server は REST API を提供します。デフォルトのベース URL:

```
http://localhost:3200/api/v1
```

すべてのリクエスト・レスポンスは `application/json` 形式です。

### リクエストフロー

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API Server
    participant S as Scheduler
    participant E as Engine

    C->>A: POST /api/v1/runs
    A->>A: 認証チェック
    A->>S: ワークフローをキューに追加
    S-->>A: run_id を返却
    A-->>C: 202 Accepted { run_id }
    S->>E: 実行開始
    C->>A: GET /api/v1/runs/{run_id}
    A-->>C: 200 OK { status: "running" }
    E-->>S: 実行完了
    C->>A: GET /api/v1/runs/{run_id}
    A-->>C: 200 OK { status: "completed" }
```

## 認証

認証が有効な場合、すべてのリクエストに `Authorization` ヘッダーが必要です。

```bash
curl -H "Authorization: Bearer <your-token>" \
  http://localhost:3200/api/v1/workflows
```

| ヘッダー | 値 |
|---|---|
| `Authorization` | `Bearer <token>` |
| `Content-Type` | `application/json` |

> [!NOTE]
> トークンは `arcflow.config.yml` の `server.auth.token` で設定します。詳しくは [設定リファレンス](configuration.md#サーバー設定) を参照してください。

## エンドポイント一覧

### Workflows

#### `GET /api/v1/workflows`

登録済みワークフローの一覧を取得します。

**レスポンス例:**

```json
{
  "data": [
    {
      "name": "build-and-test",
      "description": "アプリのビルドとテストを実行する",
      "steps_count": 4,
      "last_run": "2026-02-27T10:30:00Z",
      "schedule": null
    },
    {
      "name": "nightly-backup",
      "description": "日次のデータベースバックアップ",
      "steps_count": 2,
      "last_run": "2026-02-27T02:00:00Z",
      "schedule": "0 2 * * *"
    }
  ],
  "total": 2
}
```

---

#### `GET /api/v1/workflows/{name}`

指定したワークフローの詳細を取得します。

**パスパラメータ:**

| パラメータ | 型 | 説明 |
|---|---|---|
| `name` | `string` | ワークフロー名 |

**レスポンス例:**

```json
{
  "name": "build-and-test",
  "description": "アプリのビルドとテストを実行する",
  "steps": [
    {
      "id": "install",
      "run": "npm ci",
      "depends_on": []
    },
    {
      "id": "lint",
      "run": "npm run lint",
      "depends_on": ["install"]
    },
    {
      "id": "test",
      "run": "npm test",
      "depends_on": ["install"],
      "retry": { "max_attempts": 3, "delay": "5s" }
    },
    {
      "id": "build",
      "run": "npm run build",
      "depends_on": ["lint", "test"]
    }
  ],
  "connections": [],
  "env": { "NODE_ENV": "test" }
}
```

---

### Runs

#### `POST /api/v1/runs`

ワークフローの実行をトリガーします。

**リクエストボディ:**

```json
{
  "workflow": "build-and-test",
  "params": {
    "branch": "feature/new-ui"
  }
}
```

| フィールド | 型 | 必須 | 説明 |
|---|---|---|---|
| `workflow` | `string` | **Yes** | ワークフロー名 |
| `params` | `object` | No | ワークフローに渡すパラメータ |

**レスポンス:** `202 Accepted`

```json
{
  "run_id": "run_a1b2c3d4",
  "workflow": "build-and-test",
  "status": "queued",
  "created_at": "2026-02-27T12:00:00Z"
}
```

---

#### `GET /api/v1/runs/{run_id}`

実行の詳細とステータスを取得します。

**ステータスの遷移:**

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running
    running --> completed
    running --> failed
    running --> cancelled
    failed --> queued : リトライ
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

**レスポンス例:**

```json
{
  "run_id": "run_a1b2c3d4",
  "workflow": "build-and-test",
  "status": "completed",
  "created_at": "2026-02-27T12:00:00Z",
  "started_at": "2026-02-27T12:00:01Z",
  "finished_at": "2026-02-27T12:04:24Z",
  "duration": "4m23s",
  "steps": [
    { "id": "install", "status": "completed", "duration": "45s" },
    { "id": "lint",    "status": "completed", "duration": "12s" },
    { "id": "test",    "status": "completed", "duration": "3m10s" },
    { "id": "build",   "status": "completed", "duration": "16s" }
  ]
}
```

---

#### `GET /api/v1/runs`

実行履歴を取得します。

**クエリパラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `workflow` | `string` | — | ワークフロー名でフィルタ |
| `status` | `string` | — | ステータスでフィルタ |
| `limit` | `int` | `20` | 取得件数 (最大 100) |
| `offset` | `int` | `0` | オフセット |

---

#### `POST /api/v1/runs/{run_id}/cancel`

実行中のワークフローをキャンセルします。

**レスポンス:** `200 OK`

```json
{
  "run_id": "run_a1b2c3d4",
  "status": "cancelled"
}
```

---

### Schedules

#### `GET /api/v1/schedules`

スケジュールの一覧を取得します。

**レスポンス例:**

```json
{
  "data": [
    {
      "workflow": "nightly-backup",
      "cron": "0 2 * * *",
      "enabled": true,
      "next_run": "2026-02-28T02:00:00Z",
      "last_run": "2026-02-27T02:00:00Z"
    }
  ],
  "total": 1
}
```

---

#### `PATCH /api/v1/schedules/{workflow}`

スケジュールを更新します。

**リクエストボディ:**

```json
{
  "enabled": false
}
```

---

### Health

#### `GET /api/v1/health`

サーバーのヘルスチェック。認証不要。

**レスポンス:** `200 OK`

```json
{
  "status": "healthy",
  "version": "2.4.0",
  "uptime": "3d 12h 45m",
  "checks": {
    "database": "ok",
    "queue": "ok",
    "disk_space": "ok"
  }
}
```

## エラーレスポンス

すべてのエラーは統一されたフォーマットで返されます。

```json
{
  "error": {
    "code": "WORKFLOW_NOT_FOUND",
    "message": "Workflow 'unknown-flow' does not exist",
    "details": null
  }
}
```

### HTTP ステータスコード

| コード | 説明 |
|---|---|
| `200` | 成功 |
| `202` | 受理済み (非同期処理を開始) |
| `400` | リクエスト不正 |
| `401` | 認証エラー |
| `404` | リソースが見つからない |
| `409` | 競合 (例: 同名ワークフローの重複実行) |
| `429` | レート制限超過 |
| `500` | サーバー内部エラー |

## ページネーション

一覧系の API は `limit` / `offset` パラメータでページネーションできます。

```bash
# 21件目から10件取得
curl "http://localhost:3200/api/v1/runs?offset=20&limit=10"
```

レスポンスの `total` フィールドで全件数を確認できます。

---

次のステップ: [FAQ →](faq.md)
