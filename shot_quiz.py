from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    for name, vp, dsf, mob in (("phone",{"width":390,"height":844},3,True), ("ipad",{"width":1024,"height":768},2,False)):
        c = b.new_context(viewport=vp, device_scale_factor=dsf, is_mobile=mob, has_touch=mob)
        pg = c.new_page(); pg.goto("file:///workspace/work/teenieping/index.html")
        pg.wait_for_timeout(900)
        pg.click('#screen-home .mode-card[data-mode="blank"]')
        pg.wait_for_timeout(2600)
        pg.screenshot(path=f"/workspace/work/teenieping/check/quiz_{name}.png")
        c.close()
    b.close()
