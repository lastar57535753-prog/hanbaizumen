"""21cloud入力.json を検査し、Claude in Chrome 用の貼り付けJSも書き出す（どの物件でも使える版）。

使い方:
  python check.py                       物件/ 以下の 21cloud入力.json をすべて検査
  python check.py 物件/○○マンション      フォルダ以下をすべて検査
  python check.py 物件/○○/21cloud入力.json  1件だけ検査
NG が1件でもあれば終了コード1。
"""
import json, glob, os, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def repo_root():
    d = HERE
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, ".git")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


REPO = repo_root()
LIMITS = {
    "txtSalesPointForCopy": 500, "txtSalesPoint100": 100, "txtSalesPoint80": 80,
    "txtSalesPointSheet": 72, "txtHomesSalesPoint": 50, "txtAthomeStaffComment": 100,
    "txtAthomeBukkenCharmPoint": 500, "txtYahooStaffComment": 500,
    "txtStaffCommentForCopy": 500, "txtHomesStaffComment": 400, "txtBikoForCopy": 300,
    "txtBiko300": 300, "txtHomesBikou": 160, "txtAthomeBikou": 300, "txtBikou40": 40,
    "txtBikouSheet": 100, "txtYahooOtherSummary": 1000,
}
NG = ["希少", "完璧", "万全", "日本一", "特選", "厳選", "格安", "掘り出し", "破格", "完全",
      "絶対", "最高", "一流", "抜群", "当社だけ", "業界初", "No.1", "Ｎｏ．１", "超一等",
      "仲介手数料", "激安", "最上級", "至高", "究極", "唯一", "日本初", "特級"]
INTERNAL = ["透かし", "差替", "要確認", "未確認", "要許可", "社内", "TODO", "hold", "※確認", "図面値", "(推測)", "（推測）"]
CATS = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 21, 22, 23, 37, 38, 44}
# 出稿に必要な基本項目（basic の「項目」名）。無ければ警告
REQUIRED = ["価格", "所在地", "交通1", "所在階", "間取り", "専有面積", "築年月", "管理費", "修繕積立金"]


def resolve(f, json_dir):
    if not f:
        return ""
    if os.path.isabs(f):
        return f
    for base in (REPO, json_dir):
        p = os.path.join(base, f)
        if os.path.isfile(p):
            return p
    return os.path.join(REPO, f)


def halfwidth(s):
    return [c for c in s if c != "\n" and unicodedata.east_asian_width(c) in ("Na", "H")]


def check(path):
    errs, warns = [], []
    jdir = os.path.dirname(os.path.abspath(path))
    d = json.load(open(path, encoding="utf-8"))
    staff = d.get("staff") or "岩澤"
    cm = d.get("comments", {})
    for k, lim in LIMITS.items():
        v = cm.get(k)
        if not v:
            errs.append(f"{k}: 空")
            continue
        n = len(v)
        if n > lim:
            errs.append(f"{k}: {n}/{lim} 超過")
        elif n < lim * 0.9:
            warns.append(f"{k}: {n}/{lim}（90%未満）")
        for w in NG:
            if w in v:
                errs.append(f"{k}: 禁止語「{w}」")
        for w in INTERNAL:
            if w in v:
                errs.append(f"{k}: 社内向け注記「{w}」が掲載文に入っている")
    hw = halfwidth(cm.get("txtAthomeStaffComment", ""))
    if hw:
        errs.append(f"txtAthomeStaffComment: 半角文字 {''.join(sorted(set(hw)))}")
    for k in ("txtHomesStaffComment", "txtYahooStaffComment"):
        if not cm.get(k, "").startswith(f"担当の{staff}です。"):
            warns.append(f"{k}: 「担当の{staff}です。」で始まっていない")

    names = {b.get("項目"): b for b in d.get("basic", [])}
    for k in REQUIRED:
        b = names.get(k)
        if not b or not str(b.get("値", "")).strip():
            warns.append(f"基本項目「{k}」が空（図面にも無ければ一時保存になる）")
        elif not b.get("出典"):
            errs.append(f"基本項目「{k}」に出典がない")
    price = names.get("価格", {}).get("値", "")
    if price and not str(price).replace(",", "").isdigit():
        errs.append(f"価格は万円単位の数字だけにする: {price}")

    imgs = d.get("images", [])
    if not imgs:
        warns.append("掲載写真が0枚")
    for im in imgs + d.get("images_pending_permission", []):
        f = im.get("file", "")
        if not os.path.isfile(resolve(f, jdir)):
            errs.append(f"画像なし: {f}")
        uf = im.get("upload_file")
        if not uf or not os.path.isfile(resolve(uf, jdir)):
            errs.append(f"アップロード用写真なし（prepare_photos.py を実行）: {uf or f}")
        elif ".." in uf.replace(os.sep, "/").split("/"):
            errs.append(f"アップロード用写真がリポジトリ外: {uf}")
        if im.get("category") not in CATS:
            errs.append(f"カテゴリ値不正: {f} {im.get('category')}")
        c20, c100 = im.get("comment20", ""), im.get("comment100", "")
        if len(c20) > 20:
            errs.append(f"comment20超過 {len(c20)}: {f}")
        if len(c100) > 100:
            errs.append(f"comment100超過 {len(c100)}: {f}")
        for w in NG:
            if w in c20 + c100:
                errs.append(f"画像コメント禁止語「{w}」: {f}")
        for w in INTERNAL:
            if w in c20 + c100:
                errs.append(f"画像コメントに社内向け注記「{w}」: {f}")
    for im in imgs:
        if not im.get("permission"):
            errs.append(f"掲載写真に転載の根拠（permission）がない: {im.get('file')}")
        if im.get("watermark") is not False:
            errs.append(f"透かし・他社ロゴの目視確認が済んでいない（watermark:false にする）: {im.get('file')}")
        sz = im.get("upload_size")
        if sz and max(sz) < 400:
            warns.append(f"写真が小さい（長辺{max(sz)}px）: {im.get('file')}")
    return d, errs, warns, len(imgs), len(d.get("images_pending_permission", []))


def js_comments(d):
    body = json.dumps(d["comments"], ensure_ascii=False, indent=1)
    return ("// 21Cloud キャッチコピー登録モーダルを開いた状態で javascript_tool に貼る\n"
            "(() => {\n"
            "const doc = [...document.querySelectorAll('iframe')].filter(f => f.offsetWidth > 300 && !f.id).pop().contentDocument;\n"
            f"const V = {body};\n"
            "const r = {};\n"
            "for (const [id, v] of Object.entries(V)) {\n"
            "  const el = doc.querySelector('#' + id);\n"
            "  if (!el) { r[id] = 'NOT FOUND'; continue; }\n"
            "  el.value = v;\n"
            "  ['input','keyup','change','blur'].forEach(ev => el.dispatchEvent(new Event(ev, {bubbles: true})));\n"
            "  r[id] = el.value.length + (el.maxLength > 0 ? '/' + el.maxLength : '');\n"
            "}\n"
            "return JSON.stringify(r);\n"
            "})();\n")


def targets(args):
    if not args:
        args = [os.path.join(REPO, "物件")]
    out = []
    for a in args:
        if os.path.isfile(a):
            out.append(a)
        else:
            out += glob.glob(os.path.join(a, "**", "21cloud入力.json"), recursive=True)
    return sorted(set(out))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    paths = targets(sys.argv[1:])
    if not paths:
        sys.exit("21cloud入力.json が見つかりません")
    ok = 0
    for p in paths:
        rel = os.path.relpath(p, REPO)
        try:
            d, e, w, ni, np_ = check(p)
        except Exception as ex:
            print(f"[NG] {rel}\n   ERR 読込エラー {ex}")
            continue
        if d.get("comments"):
            open(os.path.join(os.path.dirname(p), "21cloud_コメント貼付.js"), "w", encoding="utf-8").write(js_comments(d))
        st = "OK" if not e else "NG"
        ok += not e
        print(f"[{st}] {rel}  写真 掲載{ni}／要許可{np_}  hold{len(d.get('hold', []))}")
        for x in e:
            print("   ERR", x)
        for x in w:
            print("   warn", x)
    print(f"--- {ok}/{len(paths)} 住戸 OK")
    sys.exit(0 if ok == len(paths) else 1)
