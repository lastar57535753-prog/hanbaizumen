# 21Cloud 登録用の物件フォルダ

ここに物件ごとのフォルダを作り、資料と写真を入れると、Claude Code が 21Cloud への登録まで自動で行います。

## 1. 物件を入れる
```
物件/
  ○○マンション/
    1203号室/             ← 住戸ごとにフォルダ（住戸が1つなら省略してよい）
      販売図面.pdf         ← 販売図面（必須）。謄本・重説などもあれば一緒に
      写真/                ← 写真があれば入れる（無くてもよい）
```
- フォルダ名とファイル名は自由です（日本語OK）。
- 元付のHPのURLがあれば、`メモ.txt` に書いて入れておくと写真集めが速くなります。

## 2. 準備（データ作り）
Claude Code で次のように打ちます。
```
/21cloud-junbi 物件/○○マンション
```
→ 価格・面積などの入力データ、コメント、掲載写真がそろいます。
→ `21cloud_掲載写真一覧.png` を開くと、写真とコメントを確認できます。

## 3. 登録
1. PowerShell で次を実行します（Edge が開きます）。
   ```
   cd $HOME\hanbaizumen
   powershell -ExecutionPolicy Bypass -File skills\21cloud-touroku\起動_21cloud.ps1
   ```
2. 開いた Edge で 21Cloud にログインし、PowerShell に戻って Enter を押します（Claude Code が起動します）。
3. Claude Code で次のように打ちます。
   ```
   /21cloud-touroku 物件/○○マンション
   ```
→ 登録・写真・コメント・出稿まで自動で進みます。結果は `物件/21cloud登録ログ.md` に残ります。

## Mac で使うとき
やることは同じです。違うのは「3. 登録」の1だけです。

1. 最初の1回だけ、ターミナルで次を実行します。
   ```
   cd ~
   git clone -b claude/happy-archimedes-g1g1nb https://github.com/lastar57535753-prog/hanbaizumen.git
   pip3 install playwright pillow
   ```
2. 登録のたびに、ターミナルで次を実行します。
   ```
   cd ~/hanbaizumen
   bash skills/21cloud-touroku/起動_21cloud_mac.command
   ```
   - Edge が入っていれば Edge、無ければ自動操作専用のブラウザ（Chromium）が開きます。
   - 普段使いの Chrome は使いません。
   - 開いたブラウザで 21Cloud にログインし、ターミナルに戻って Enter を押すと Claude Code が起動します。
3. あとは Windows と同じく `/21cloud-junbi` → `/21cloud-touroku` です。

## 決まりごと（自動で守ります）
- 数値は販売図面の値で入れる。図面に無い数値は空欄。
- 透かし・他社ロゴの入った写真は使わない。
- すでに21Cloudにある物件は二重登録せず更新する。
- at home の公開チェックでエラーが出たら直してから次へ。
