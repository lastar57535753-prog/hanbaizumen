"""自動操作用のブラウザ（デバッグポート 9222）を用意し、21Cloud にログインできるまで待つ。

  python browser.py            ブラウザが無ければ開く → ログイン済みになるまで待つ（最大9分。終わったら再実行）
  python browser.py --check    今の状態だけ表示（ログイン済みなら終了コード0）

- Windows：Edge　Mac：Edge、無ければ Playwright の Chromium（普段使いの Chrome は使わない）
- プロフィールは普段のブラウザと別（~/edge-21cloud）。ログイン状態は次回も残る。
- ログインは依頼者が自分で行う。このスクリプトはパスワードを扱わない。
"""
import argparse, os, platform, subprocess, sys, time, urllib.request

CDP = "http://localhost:9222"
URL = "https://sfa.century21.ne.jp/chukaio/21cloud/bukken_TypeSelectBaibai"


def port_up():
    try:
        urllib.request.urlopen(CDP + "/json/version", timeout=2)
        return True
    except Exception:
        return False


def browser_path():
    if os.environ.get("C21_BROWSER"):  # 使うブラウザを指定したいとき
        return os.environ["C21_BROWSER"], os.path.join(os.path.expanduser("~"), "edge-21cloud")
    sysname = platform.system()
    cands = []
    if sysname == "Windows":
        cands = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
    elif sysname == "Darwin":
        cands = ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    for c in cands:
        if os.path.exists(c):
            return c, os.path.join(os.path.expanduser("~"), "edge-21cloud")
    subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], capture_output=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        return p.chromium.executable_path, os.path.join(os.path.expanduser("~"), "chromium-21cloud")


def launch():
    exe, profile = browser_path()
    args = [exe, "--remote-debugging-port=9222", f"--user-data-dir={profile}", "--no-first-run", URL]
    kw = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if platform.system() == "Windows":
        kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen(args, **kw)
    for _ in range(30):
        if port_up():
            return True
        time.sleep(1)
    return False


LOGGED_IN = ["ログアウト", "物件登録", "帳票出力", "履歴表示", "TOP表示", "物件一覧"]


def state():
    """'login'（ログイン画面）/ 'ok'（ログイン済みの画面が出ている）/ 'unknown'（白い画面など）/ 'none'（21Cloudのタブなし）"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.connect_over_cdp(CDP)
        pages = [pg for c in br.contexts for pg in c.pages if "century21" in pg.url]
        if not pages:
            return "none"
        seen = "unknown"
        for pg in pages:
            try:
                body = pg.inner_text("body") or ""
                if pg.query_selector("input[type=password]") or "ログイン画面へ戻る" in body:
                    seen = "login"
                    continue
                texts = body + "".join(f.evaluate("() => document.body ? document.body.innerText : ''")
                                       for f in pg.frames[1:] if not f.is_detached())
                if any(w in texts for w in LOGGED_IN):
                    return "ok"
            except Exception:
                continue
        return seen


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--timeout", type=int, default=540, help="ログインを待つ秒数（Claude Code のコマンド上限10分に収まる値）")
    a = ap.parse_args()
    if not port_up():
        if a.check:
            print("ブラウザ未起動"); sys.exit(1)
        print("自動操作用のブラウザを開きます…", flush=True)
        if not launch():
            print("ブラウザを開けませんでした。自動操作用の窓（edge-21cloud）を全部閉じてから、もう一度実行してください。")
            sys.exit(1)
    st = state()
    if a.check:
        print({"ok": "ログイン済み", "login": "ログインが必要", "unknown": "21Cloudの画面が出ていない（白い画面など）", "none": "21Cloudのタブなし"}[st]); sys.exit(0 if st == "ok" else 1)
    if st == "none":
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            br = p.chromium.connect_over_cdp(CDP)
            ctx = br.contexts[0] if br.contexts else br.new_context()
            ctx.new_page().goto(URL)
        st = state()
    t0 = time.time()
    told = False
    while st != "ok":
        if not told:
            print("【依頼者へ】開いたブラウザで 21Cloud にログインしてください。"
                  "（白い画面やタイムアウト画面なら、アドレス欄に " + URL + " を入れて開き、「ログイン画面へ戻る」）"
                  "ログインできれば自動で先へ進みます。", flush=True)
            told = True
        if time.time() - t0 > a.timeout:
            print("まだログインされていません（もう一度このコマンドを実行すると待ち直します）"); sys.exit(2)
        time.sleep(5)
        st = state()
    print("21Cloud ログイン済み。接続 OK")


if __name__ == "__main__":
    main()
