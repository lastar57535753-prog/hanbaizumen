---
description: 準備済みの物件を、Edge（localhost:9222）経由で21Cloudに登録・出稿する
argument-hint: <物件フォルダ（空なら物件/以下の未登録すべて）>
---
`skills/21cloud-touroku/SKILL.md` を読み、その「B. 登録」の手順と「依頼者の方針」に従って、21Cloud に登録・出稿してください。

対象：$ARGUMENTS（空なら `物件/` 以下で、`物件/21cloud登録ログ.md` に「出稿済」と無い住戸すべて）

- ブラウザは自動操作用の Edge（Mac では Edge または Chromium）。http://localhost:9222 に接続済みで、21Cloud にはログイン済み（Playwright の connect_over_cdp を使う）。
- 最初に `python skills/21cloud-touroku/scripts/browser.py` でブラウザとログインを確認し（未ログインなら私にログインを頼んで待つ）、次に `python skills/21cloud-touroku/scripts/check.py` を実行すること。
- すでに21Cloudにある物件は二重に登録せず、更新すること。
- 登録後の「公開チェック」で at home エラーが出たら、直して再登録し、エラー0にしてから次へ進むこと。
- ログイン画面以外では私に確認せず、最後まで進めること。終わったら、住戸ごとの状態を一覧で報告すること。
