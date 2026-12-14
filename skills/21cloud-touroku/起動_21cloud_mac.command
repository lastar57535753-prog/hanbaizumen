#!/bin/bash
# 21Cloud 自動登録の起動（Mac）
#   使い方：ターミナルで  bash skills/21cloud-touroku/起動_21cloud_mac.command
#   （Finder でダブルクリックしても動きます）
# 自動操作用のブラウザを、普段のブラウザとは別の窓・別のプロフィールで開く。
# 普段使いの Chrome は使わない（Edge があれば Edge、無ければ Playwright の Chromium）。
cd "$(dirname "$0")/../.." || exit 1
URL="https://sfa.century21.ne.jp/chukaio/21cloud/bukken_TypeSelectBaibai"
PROFILE="$HOME/edge-21cloud"
EDGE="/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"

if [ -x "$EDGE" ]; then
  BROWSER="$EDGE"
else
  echo "Edge が無いので、Playwright の Chromium を使います"
  python3 -m playwright install chromium >/dev/null 2>&1
  BROWSER="$(python3 -c 'from playwright.sync_api import sync_playwright as s; p=s().start(); print(p.chromium.executable_path); p.stop()')"
  PROFILE="$HOME/chromium-21cloud"
fi

"$BROWSER" --remote-debugging-port=9222 --user-data-dir="$PROFILE" --no-first-run "$URL" >/dev/null 2>&1 &

echo ""
echo "開いたブラウザで 21Cloud にログインしてください。"
echo "（タイムアウト画面が出たら「ログイン画面へ戻る」を押す）"
read -r -p "ログインできたら Enter を押してください " _

if curl -s http://localhost:9222/json/version >/dev/null; then
  echo "ブラウザとの接続 OK"
else
  echo "ブラウザに接続できません。開いた自動操作用の窓を閉じてから、もう一度実行してください。"
  exit 1
fi

git pull
claude
