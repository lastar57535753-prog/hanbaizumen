# 21Cloud 自動登録の起動（Windows PowerShell）
#   使い方：hanbaizumen フォルダで  powershell -ExecutionPolicy Bypass -File skills\21cloud-touroku\起動_21cloud.ps1
# 1) 自動操作用の Edge を開く（普段の Edge とは別の窓。ログイン状態は次回も残る）
# 2) 21Cloud にログインしたら Enter を押す → Claude Code が起動する

$edge = @(
  "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
  "C:\Program Files\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $edge) { Write-Host "Edge が見つかりません"; exit 1 }

$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$url  = "https://sfa.century21.ne.jp/chukaio/21cloud/bukken_TypeSelectBaibai"
Start-Process $edge -ArgumentList "--remote-debugging-port=9222", "--user-data-dir=`"$HOME\edge-21cloud`"", $url

Write-Host ""
Write-Host "開いた Edge で 21Cloud にログインしてください。"
Write-Host "（タイムアウト画面が出たら「ログイン画面へ戻る」を押す）"
Read-Host "ログインできたら Enter を押してください"

try { Invoke-WebRequest -UseBasicParsing http://localhost:9222/json/version | Out-Null; Write-Host "Edge との接続 OK" }
catch { Write-Host "Edge に接続できません。Edge を全部閉じてから、もう一度このファイルを実行してください。"; exit 1 }

Set-Location $repo
git pull
claude
