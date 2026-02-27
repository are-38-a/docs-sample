# よくある質問 (FAQ)

[← README に戻る](../README.md)

---

## 目次

- [一般的な質問](#一般的な質問)
- [インストール・セットアップ](#インストールセットアップ)
- [ワークフロー定義](#ワークフロー定義)
- [実行・パフォーマンス](#実行パフォーマンス)
- [トラブルシューティング](#トラブルシューティング)

---

## 一般的な質問

### ArcFlow は無料ですか?

はい。ArcFlow は Apache License 2.0 のオープンソースソフトウェアです。個人利用・商用利用ともに無料でお使いいただけます。

### CI/CD ツール (GitHub Actions, Jenkins 等) との違いは?

ArcFlow はデプロイパイプラインに限らず、**あらゆるワークフロー**を対象としています。

| 比較項目 | CI/CD ツール | ArcFlow |
|---|---|---|
| 主な用途 | ビルド・テスト・デプロイ | 汎用ワークフロー自動化 |
| トリガー | Git イベント | スケジュール, API, CLI, Git イベント |
| データ連携 | プラグイン依存 | 40+ ビルトインコネクタ |
| 実行環境 | クラウド / セルフホスト | ローカル / セルフホスト |
| 学習コスト | 中〜高 | 低 (YAML + CLI) |

> [!TIP]
> ArcFlow は CI/CD ツールの**置き換え**ではなく**補完**として使うこともできます。GitHub Actions から `arcflow run` を呼び出す構成も一般的です。

### どんなユースケースに向いていますか?

<details>
<summary>代表的なユースケース</summary>

- **データパイプライン** — ETL/ELT の定義・スケジュール実行
- **定期バッチ処理** — 日次レポート生成、バックアップ、クリーンアップ
- **デプロイ自動化** — マルチステージデプロイ、ロールバック
- **監視・アラート** — ヘルスチェック、異常検知、通知
- **開発ワークフロー** — テスト実行、リリースノート生成、DB マイグレーション

</details>

---

## インストール・セットアップ

### `brew install` が失敗します

tap が追加されていることを確認してください:

```bash
brew tap arcflow/tap
brew install arcflow
```

Homebrew 自体のアップデートも試してみてください:

```bash
brew update
brew install arcflow
```

### Windows で使えますか?

WSL2 (Windows Subsystem for Linux) 環境での利用をサポートしています。ネイティブ Windows 環境では Docker 経由でご利用ください。

```bash
# WSL2 内で
brew install arcflow/tap/arcflow

# または Docker Desktop 経由
docker pull ghcr.io/arcflow/arcflow:latest
```

### `arcflow doctor` で Node.js の警告が出ます

ArcFlow CLI は Node.js v18 以上を必要とします。バージョンを確認してください:

```bash
node --version
```

> [!TIP]
> [nvm](https://github.com/nvm-sh/nvm) を使って複数の Node.js バージョンを管理するのがおすすめです。

---

## ワークフロー定義

### ステップ間で値を受け渡すには?

`outputs` と `${steps.<id>.outputs.<key>}` 構文を使います。

```yaml
steps:
  - id: generate
    run: echo "value=hello" >> $ARCFLOW_OUTPUT

  - id: consume
    run: echo "Received ${steps.generate.outputs.value}"
    depends_on: [generate]
```

### 条件付きでステップをスキップするには?

`condition` フィールドで式を指定します:

```yaml
steps:
  - id: deploy
    run: ./deploy.sh
    condition: ${params.env} == "production"

  - id: notify-prod
    connector: slack
    action: send
    params:
      message: "本番デプロイ完了"
    depends_on: [deploy]
    condition: ${steps.deploy.status} == "completed"
```

### 並列度を制限するには?

グローバル設定と個別ステップの両方で制御できます:

```yaml
# arcflow.config.yml でグローバルに設定
engine:
  max_parallel: 2

# 個別のワークフローで設定
name: heavy-workflow
max_parallel: 1    # このワークフロー内では直列実行
```

---

## 実行・パフォーマンス

### ワークフローのタイムアウトを変更するには?

3 つのレベルで設定できます:

```
ステップレベル > ワークフローレベル > グローバル設定
```

```yaml
# ワークフローレベル
name: long-running
timeout: 2h

steps:
  - id: quick-step
    run: echo "done"
    timeout: 10s        # ステップレベル (このステップだけ 10s)

  - id: slow-step
    run: ./heavy-task.sh
    # timeout 未指定 → ワークフローレベルの 2h が適用
```

### 実行ログを確認するには?

```bash
# 最新の実行ログ
arcflow logs

# 特定の実行
arcflow logs run_a1b2c3d4

# リアルタイムで追跡
arcflow logs -f

# 特定のステップだけ
arcflow logs run_a1b2c3d4 --step transform
```

---

## トラブルシューティング

### `Error: ECONNREFUSED` が表示される

サーバーが起動していません。CLI 単体での実行には問題ありませんが、ダッシュボードやスケジュール実行にはサーバーが必要です。

```bash
arcflow server start
```

### `Error: Circular dependency detected`

ワークフローのステップ間に循環参照があります。`depends_on` の定義を見直してください。

```mermaid
graph LR
    A --> B --> C --> A

    style A fill:#e74c3c,stroke:#e74c3c,color:#fff
    style B fill:#e74c3c,stroke:#e74c3c,color:#fff
    style C fill:#e74c3c,stroke:#e74c3c,color:#fff
```

> 上のような循環は許可されていません。依存関係が DAG (有向非巡回グラフ) になるように修正してください。

### `Error: Secret 'XXX' not found`

シークレットが登録されていません:

```bash
# 登録済みのシークレットを確認
arcflow secret list

# 新しいシークレットを追加
arcflow secret set XXX "your-value"
```

### ステップが `stuck` 状態になる

まれに実行中のステップがハングすることがあります。以下の手順で対処してください:

1. 実行をキャンセル:
   ```bash
   arcflow cancel run_a1b2c3d4
   ```

2. 原因を調査:
   ```bash
   arcflow logs run_a1b2c3d4 --step <stuck-step-id>
   ```

3. 必要に応じてタイムアウトを設定:
   ```yaml
   steps:
     - id: potentially-slow
       run: ./task.sh
       timeout: 10m
   ```

> [!IMPORTANT]
> 問題が繰り返し発生する場合は、`arcflow doctor` を実行してシステム状態を確認し、`ARCFLOW_LOG_LEVEL=debug` でデバッグログを取得してください。

---

解決しない場合は [GitHub Issues](https://github.com/arcflow/arcflow/issues) でお気軽にお問い合わせください。
