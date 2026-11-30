import json
from playwright.sync_api import sync_playwright
LIVE = "https://zye1000jae-art.github.io/naeun-teenieping-hangul/"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    c.add_init_script("""
      window.__log = [];
      const st = AudioBufferSourceNode.prototype.start;
      AudioBufferSourceNode.prototype.start = function(){
        window.__log.push([performance.now()|0, 'src.start', (this.buffer ? Math.round(this.buffer.duration*1000) : 0)]);
        return st.apply(this, arguments);
      };
    """)
    pg = c.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
    pg.goto(LIVE, wait_until="load"); pg.wait_for_timeout(1800)
    pg.reload(wait_until="load"); pg.wait_for_timeout(1800)
    print('typeof playClip', pg.evaluate("() => typeof window.playClip"))
    pg.evaluate("() => window.__log = []")
    pg.click('#screen-home .mode-card[data-mode="blank"]')
    pg.wait_for_timeout(4000)
    print('start log:', pg.evaluate("() => window.__log"))
    pg.evaluate("""() => { const st=window.__naeun.state; const q=st.questions[st.idx];
        const b=Array.from(document.querySelectorAll('#choices .choice')).find(x=>x.textContent.trim()===q.answer);
        b.click(); }""")
    pg.wait_for_timeout(5000)
    pg.evaluate("() => window.__log = []")
    pg.click('#btnCharNext')
    pg.wait_for_timeout(6000)
    print('after next:', pg.evaluate("() => window.__log"))
    print('prog', pg.evaluate("() => document.getElementById('progText').textContent"), errs)
    b.close()
