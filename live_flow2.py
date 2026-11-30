import json
from playwright.sync_api import sync_playwright
LIVE = "https://zye1000jae-art.github.io/naeun-teenieping-hangul/"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = c.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
    pg.on("console", lambda m: errs.append(m.type+":"+m.text) if m.type=="error" else None)
    pg.goto(LIVE, wait_until="load"); pg.wait_for_timeout(1800)
    pg.reload(wait_until="load"); pg.wait_for_timeout(1800)
    pg.evaluate("""() => { window.__log=[];
        const wrap = (name) => { const o = window[name];
          window[name] = function(){ window.__log.push([performance.now()|0, name, JSON.stringify([].slice.call(arguments)).slice(0,60)]); return o.apply(this, arguments); }; };
        ['playClip','closeCharCard','renderQuestion','whenVoiceIdle'].forEach(wrap);
    }""")
    pg.click('#screen-home .mode-card[data-mode="blank"]')
    pg.wait_for_timeout(4000)
    pg.evaluate("""() => { const st=window.__naeun.state; const q=st.questions[st.idx];
        const b=Array.from(document.querySelectorAll('#choices .choice')).find(x=>x.textContent.trim()===q.answer);
        b.click(); }""")
    pg.wait_for_timeout(5000)
    pg.evaluate("() => window.__log = []")
    pg.click('#btnCharNext')
    pg.wait_for_timeout(7000)
    log = pg.evaluate("() => window.__log")
    for t, n, a in log:
        print("%6d %-15s %s" % (t, n, a))
    print('prog', pg.evaluate("() => document.getElementById('progText').textContent"))
    print('errors', errs)
    b.close()
