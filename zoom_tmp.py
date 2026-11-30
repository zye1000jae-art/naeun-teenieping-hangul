from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.goto("file:///workspace/work/teenieping/index.html"); pg.wait_for_timeout(1500)
    pg.locator('#screen-home .mode-card').nth(3).screenshot(path="/workspace/work/teenieping/check/card_zoom.png")
    print(pg.evaluate("""() => { const i=document.querySelector('#screen-home .mode-card .ico');
      const cs=getComputedStyle(i);
      return {bg:cs.backgroundImage, bs:cs.boxShadow, br:cs.borderRadius, w:cs.width}; }"""))
    b.close()
