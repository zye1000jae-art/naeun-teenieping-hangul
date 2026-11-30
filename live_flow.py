import json
from playwright.sync_api import sync_playwright
LIVE = "https://zye1000jae-art.github.io/naeun-teenieping-hangul/"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = c.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
    pg.on("console", lambda m: errs.append(m.type+":"+m.text) if m.type=="error" else None)
    pg.goto(LIVE, wait_until="load"); pg.wait_for_timeout(2000)
    pg.reload(wait_until="load"); pg.wait_for_timeout(2000)
    pg.evaluate("""() => { window.__log=[]; const o=window.playClip;
        window.playClip=function(k,op){ window.__log.push([performance.now()|0,'clip',k]); return o(k,op); }; }""")
    pg.click('#screen-home .mode-card[data-mode="blank"]')
    pg.wait_for_timeout(3500)
    w = pg.evaluate("""() => { const st=window.__naeun.state; const q=st.questions[st.idx];
        const b=Array.from(document.querySelectorAll('#choices .choice')).find(x=>x.textContent.trim()===q.answer);
        b.click(); return q.pic.word; }""")
    pg.wait_for_timeout(5000)
    rep = {'word': w, 'char_open': pg.evaluate("() => document.getElementById('charOverlay').classList.contains('show')")}
    pg.evaluate("() => window.__log = []")
    pg.click('#btnCharNext')
    pg.wait_for_timeout(3000)
    rep['after_next'] = pg.evaluate("() => [document.getElementById('progText').textContent, document.querySelector('.screen.active').id]")
    rep['log'] = pg.evaluate("() => window.__log")
    rep['errors'] = errs
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    b.close()
