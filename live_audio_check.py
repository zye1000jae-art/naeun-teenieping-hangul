import json
from playwright.sync_api import sync_playwright
LIVE = "https://zye1000jae-art.github.io/naeun-teenieping-hangul/"
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    for name, vp, dsf, mob in (("phone",{"width":390,"height":844},3,True), ("ipad",{"width":1024,"height":768},2,False)):
        c = b.new_context(viewport=vp, device_scale_factor=dsf, is_mobile=mob, has_touch=mob)
        pg = c.new_page(); errs=[]; audio=[]
        pg.on("console", lambda m: errs.append(m.type+":"+m.text) if m.type=="error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
        pg.on("request", lambda r: audio.append(r.url.split('/')[-1]) if '/audio/' in r.url else None)
        pg.goto(LIVE, wait_until="load"); pg.wait_for_timeout(2500)
        pg.reload(wait_until="load"); pg.wait_for_timeout(2500)
        d = {}
        d['scroll'] = pg.evaluate("() => [document.documentElement.scrollHeight, innerHeight]")
        d['screen'] = pg.evaluate("""() => { const e=document.getElementById('screen-home');
            return [e.scrollHeight, e.clientHeight, Math.round(e.getBoundingClientRect().bottom)]; }""")
        d['iframe'] = pg.evaluate("""() => { const f=document.querySelector('.vframe iframe');
            return f ? [f.src, Math.round(f.getBoundingClientRect().width), Math.round(f.getBoundingClientRect().height)] : null; }""")
        # 놀이 시작 → 음성 요청 확인
        audio.clear()
        pg.click('#screen-home .mode-card[data-mode="blank"]')
        pg.wait_for_timeout(2600)
        d['screen_after'] = pg.evaluate("() => document.querySelector('.screen.active').id")
        d['audio_requests'] = audio
        d['speak_btn'] = pg.evaluate("() => !!document.getElementById('btnSpeakWord')")
        d['errors'] = errs
        out[name] = d
        c.close()
    b.close()
print(json.dumps(out, ensure_ascii=False, indent=1))
