"""21cloud入力.json の写真を、21Cloud にアップロードしやすい形に整える。

  python prepare_photos.py <21cloud入力.json>          写真を 21cloud_upload/ に掲載順で書き出し、json の upload_file を埋める
  python prepare_photos.py <21cloud入力.json> --sheet  あわせて確認用の一覧画像 21cloud_掲載写真一覧.png を作る

- 向きの補正（EXIF）をして、長辺 2560px 以下・JPEG に揃える
- ファイル名は「掲載順_カテゴリ名.jpg」。要許可の写真は 21cloud_upload/要許可/ に分ける
- 何度実行しても同じ結果になる（古い 21cloud_upload/ は作り直す）
"""
import argparse, glob, json, os, shutil, sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))


def repo_root():
    d = HERE
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, ".git")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


REPO = repo_root()
FONT_CANDIDATES = [  # ヒラギノ角ゴシック優先。無い環境（Windows等）は近い書体で代用
    os.environ.get("C21_FONT", ""),
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    *glob.glob(os.path.expanduser("~/.claude/skills/**/hiragino-w3.ttf"), recursive=True),
    *glob.glob("/root/.claude/skills/**/hiragino-w3.ttf", recursive=True),
    "C:/Windows/Fonts/YuGothM.ttc", "C:/Windows/Fonts/meiryo.ttc",
    os.path.join(REPO, "assets", "fonts", "NotoSansJP[wght].ttf"),
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
]


def resolve(f, json_dir):
    if os.path.isabs(f):
        return f
    for base in (REPO, json_dir):
        p = os.path.join(base, f)
        if os.path.isfile(p):
            return p
    return os.path.join(REPO, f)


def rel(p):
    return os.path.relpath(p, REPO).replace(os.sep, "/")


def font(size):
    for f in FONT_CANDIDATES:
        if os.path.isfile(f):
            try:
                return ImageFont.truetype(f, size)
            except Exception:
                pass
    return ImageFont.load_default()


def convert(src, dst, max_side):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    im.save(dst, "JPEG", quality=88, optimize=True)
    return list(im.size)


def sheet(d, jdir, out):
    imgs = sorted(d.get("images", []), key=lambda x: x.get("order", 0))
    cols, tw, th, cap = 4, 420, 300, 92
    rows = (len(imgs) + cols - 1) // cols or 1
    W, H = cols * tw + 40, rows * (th + cap) + 110
    canvas = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(canvas)
    title = f"{d.get('mansion', '')} {d.get('unit', '')}　掲載写真 {len(imgs)}枚（掲載順）"
    dr.text((20, 24), title, fill="#1A2C56", font=font(34))
    f1, f2 = font(20), font(16)
    for i, im in enumerate(imgs):
        x, y = 20 + (i % cols) * tw, 90 + (i // cols) * (th + cap)
        try:
            t = Image.open(resolve(im.get("upload_file") or im["file"], jdir)).convert("RGB")
            t.thumbnail((tw - 12, th - 12))
            canvas.paste(t, (x + (tw - t.width) // 2, y + (th - t.height) // 2))
        except Exception:
            dr.rectangle([x + 6, y + 6, x + tw - 6, y + th - 6], outline="#c00", width=3)
            dr.text((x + 20, y + th // 2), "画像なし", fill="#c00", font=f1)
        dr.text((x + 6, y + th + 4), f"{im.get('order')}. {im.get('category_label', '')}｜{im.get('comment20', '')}",
                fill="#1A2C56", font=f1)
        c = im.get("comment100", "")
        dr.text((x + 6, y + th + 32), c[:24], fill="#444", font=f2)
        dr.text((x + 6, y + th + 54), c[24:48] + ("…" if len(c) > 48 else ""), fill="#444", font=f2)
    canvas.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("--max", type=int, default=2560, help="長辺の上限px")
    ap.add_argument("--sheet", action="store_true", help="確認用の一覧画像も作る")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    jpath = os.path.abspath(a.json)
    jdir = os.path.dirname(jpath)
    d = json.load(open(jpath, encoding="utf-8"))
    up = os.path.join(jdir, "21cloud_upload")
    shutil.rmtree(up, ignore_errors=True)
    os.makedirs(os.path.join(up, "要許可"), exist_ok=True)
    problems = []
    for key, sub in (("images", ""), ("images_pending_permission", "要許可")):
        lst = sorted(d.get(key, []), key=lambda x: x.get("order", 0))
        for i, im in enumerate(lst, 1):
            im["order"] = i
            src = resolve(im["file"], jdir)
            if not os.path.isfile(src):
                problems.append(f"写真ファイルなし: {im['file']}")
                im.pop("upload_file", None)
                continue
            name = f"{i:02d}_{im.get('category_label') or 'その他'}.jpg".replace("/", "・")
            dst = os.path.join(up, sub, name)
            try:
                im["upload_size"] = convert(src, dst, a.max)
                im["upload_file"] = rel(dst)
            except Exception as e:
                problems.append(f"変換できない: {im['file']} ({e})")
                continue
            if max(im["upload_size"]) < 400:
                problems.append(f"小さい写真（長辺{max(im['upload_size'])}px）: {im['file']}")
        d[key] = lst
    json.dump(d, open(jpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"掲載 {len(d.get('images', []))}枚 / 要許可 {len(d.get('images_pending_permission', []))}枚 → {rel(up)}")
    if a.sheet:
        print("一覧:", rel(sheet(d, jdir, os.path.join(jdir, "21cloud_掲載写真一覧.png"))))
    for p in problems:
        print("注意", p)


if __name__ == "__main__":
    main()
