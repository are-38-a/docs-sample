# インストールガイド

[← README に戻る](../README.md)

---

## 目次

- [システム要件](#システム要件)
- [インストール方法](#インストール方法)
  - [Homebrew (推奨)](#homebrew-推奨)
  - [npm](#npm)
  - [Docker](#docker)
  - [手動インストール](#手動インストール)
- [インストールの確認](#インストールの確認)
- [アップグレード](#アップグレード)
- [アンインストール](#アンインストール)

---

## システム要件

| 項目 | 最小要件 | 推奨 |
|---|---|---|
| OS | macOS 12+, Ubuntu 20.04+, Windows 10+ (WSL2) | macOS 14+, Ubuntu 22.04+ |
| CPU | 2 コア | 4 コア以上 |
| メモリ | 2 GB | 8 GB 以上 |
| ディスク | 500 MB | 2 GB 以上 |
| Node.js | v18.0.0+ | v20 LTS |
| Docker ※ | 20.10+ | 24.0+ |

> [!NOTE]
> ※ Docker は `arcflow server` コマンドを使用する場合にのみ必要です。CLI 単体利用では不要です。

## インストール方法

### Homebrew (推奨)

macOS と Linux で利用できます。

```bash
# tap を追加
brew tap arcflow/tap

# インストール
brew install arcflow
```

### npm

Node.js がインストールされている環境で利用できます。

```bash
npm install -g @arcflow/cli
```

> [!WARNING]
> グローバルインストール時に `EACCES` エラーが発生する場合は、npm の[パーミッション設定](https://docs.npmjs.com/resolving-eacces-permissions-errors-when-installing-packages-globally)を確認してください。`sudo` での実行は推奨しません。

### Docker

```bash
docker pull ghcr.io/arcflow/arcflow:latest
```

Docker 経由で CLI を使用する場合:

```bash
# エイリアスを設定しておくと便利です
alias arcflow='docker run --rm -v $(pwd):/workspace -w /workspace ghcr.io/arcflow/arcflow:latest'
```

### 手動インストール

GitHub Releases からバイナリを直接ダウンロードできます。

```bash
# Linux (x86_64)
curl -fsSL https://github.com/arcflow/arcflow/releases/latest/download/arcflow-linux-x64.tar.gz \
  | tar xz -C /usr/local/bin

# macOS (Apple Silicon)
curl -fsSL https://github.com/arcflow/arcflow/releases/latest/download/arcflow-darwin-arm64.tar.gz \
  | tar xz -C /usr/local/bin
```

<details>
<summary>対応するアーキテクチャ一覧</summary>

| OS | アーキテクチャ | ファイル名 |
|---|---|---|
| Linux | x86_64 | `arcflow-linux-x64.tar.gz` |
| Linux | aarch64 | `arcflow-linux-arm64.tar.gz` |
| macOS | Intel | `arcflow-darwin-x64.tar.gz` |
| macOS | Apple Silicon | `arcflow-darwin-arm64.tar.gz` |
| Windows | x86_64 | `arcflow-windows-x64.zip` |

</details>

## インストールの確認

```bash
arcflow --version
```

```
arcflow v2.4.0 (build 20260215)
```

ヘルスチェック:

```bash
arcflow doctor
```

```
ArcFlow Doctor
──────────────────────────────────
✓ CLI binary         v2.4.0
✓ Node.js            v20.11.0
✓ Docker             v24.0.7
✓ Config file        ~/.arcflow/config.yml
✗ Server connection  Not running (optional)
──────────────────────────────────
4/5 checks passed
```

> [!TIP]
> `Server connection` は `arcflow server start` で起動できます。CLI 単体での利用には影響しません。

## アップグレード

```bash
# Homebrew
brew upgrade arcflow

# npm
npm update -g @arcflow/cli

# Docker
docker pull ghcr.io/arcflow/arcflow:latest
```

### バージョン間の互換性

```mermaid
graph LR
    V1["v1.x"] -->|"設定ファイル互換"| V2["v2.x"]
    V2 -->|"自動マイグレーション"| V24["v2.4"]

    style V1 fill:#636e72,stroke:#636e72,color:#fff
    style V2 fill:#6C5CE7,stroke:#6C5CE7,color:#fff
    style V24 fill:#00B894,stroke:#00B894,color:#fff
```

> [!IMPORTANT]
> v1.x から v2.x への移行には設定ファイルの書き換えが必要です。`arcflow migrate` コマンドで自動変換できます。

## アンインストール

```bash
# Homebrew
brew uninstall arcflow

# npm
npm uninstall -g @arcflow/cli

# 設定ファイル・データの削除 (任意)
rm -rf ~/.arcflow
```

---

次のステップ: [はじめに →](getting-started.md)
