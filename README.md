# Streamlit 株価アプリ

Streamlit を使用した日本株式の株価分析アプリケーションです。

## 機能

- 複数銘柄の株価データ表示
- 移動平均線の表示（5 日、25 日、75 日、200 日）
- 出来高の表示
- 投資利益の計算
- カスタマイズ可能な銘柄設定

## 対応銘柄

- TOYOTA (7203.T)
- NTT (9432.T)
- KANDEN (9503.T)
- EXA-W (4259.T)

## 使用方法

### ローカルでの実行

1. 必要なライブラリをインストール：

```bash
pip install streamlit pandas yfinance altair numpy
```

2. アプリケーションを起動：

```bash
streamlit run app.py
```

### デプロイ（Streamlit Community Cloud）

1. [Streamlit Community Cloud](https://share.streamlit.io/)にアクセス
2. GitHub アカウントでログイン
3. 「New app」をクリック
4. リポジトリを選択：
   - Repository: `YOUR_USERNAME/YOUR_REPO_NAME`
   - Branch: `main`
   - Main file path: `app.py`
5. 「Deploy!」をクリック

デプロイが完了すると、自動的に URL が生成され、アプリが公開されます。

## 設定

- 銘柄の取得価格と株数はサイドバーで設定可能
- 設定は`stock_config.json`に自動保存されます
- 個人の設定ファイルは`.gitignore`に含まれているため、GitHub にはアップロードされません

## 注意事項

- 株価データは Yahoo Finance API を使用して取得しています
- 投資判断は自己責任で行ってください
- このアプリは教育目的で作成されています
