import json, sys
from playwright.sync_api import sync_playwright
JS = """() => {
  const q = s => document.querySelector(s);
  const box = s => { const e=q(s); if(!e) return null; const r=e.getBoundingClientRect();
    return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]; };
  return {
    home: box('#screen-home'), hero: box('#screen-home .hero'),
    bow: box('#homeBow'), h1: box('#screen-home h1'), video: box('#homeVideo'), vframe: box('.vframe'),
    mascot: box('#homeMascot'), mini: box('#screen-home .mini-pings'),
    dex: box('#homeDex'), title: box('#screen-home .section-title'), grid: box('#screen-home .mode-grid'),
    card0: box('#screen-home .mode-card'), ico0: box('#screen-home .mode-card .ico'),
    ver: box('#screen-home .ver-tag'),
    inner:[innerWidth,innerHeight], scroll:[document.documentElement.scrollHeight, document.documentElement.scrollWidth], screenScroll:(()=>{const e=document.querySelector("#screen-home");return [e.scrollHeight,e.clientHeight,e.scrollTop]})()
  };
}"""
url = sys.argv[1] if len(sys.argv)>1 else "file:///workspace/work/teenieping/index.html"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    for name, vp, dsf, mob in (("phone",{"width":390,"height":844},3,True),("ipad",{"width":1024,"height":768},2,False)):
        c = b.new_context(viewport=vp, device_scale_factor=dsf, is_mobile=mob, has_touch=mob)
        pg = c.new_page(); pg.goto(url); pg.wait_for_timeout(1800)
        print(name, json.dumps(pg.evaluate(JS), ensure_ascii=False))
        pg.screenshot(path=f"/workspace/work/teenieping/check/v13_{name}.png")
        c.close()
    b.close()
