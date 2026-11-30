import json
from playwright.sync_api import sync_playwright
url = "file:///workspace/work/teenieping/index.html"
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = c.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
    pg.on("console", lambda m: errs.append(m.type+":"+m.text) if m.type=="error" else None)
    for mode in ("blank","maze","find","balloon","memory","trace"):
        pg.goto(url); pg.wait_for_timeout(900)
        pg.click(f'#screen-home .mode-card[data-mode="{mode}"]')
        pg.wait_for_timeout(2800)
        cur = pg.evaluate("() => document.querySelector('.screen.active').id")
        # ✕ 로 닫고 첫 화면 복귀
        pg.click('#btnClose'); pg.wait_for_timeout(800)
        back = pg.evaluate("() => document.querySelector('.screen.active').id")
        res[mode] = [cur, back]
    res['errors'] = errs
    print(json.dumps(res, ensure_ascii=False, indent=1))
    b.close()
