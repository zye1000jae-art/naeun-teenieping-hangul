import json, time
from playwright.sync_api import sync_playwright
url = "file:///workspace/work/teenieping/index.html"
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    c.add_init_script("""
      window.__played = [];
      const op = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function(){
        try{ window.__played.push([performance.now()|0, this.src.split('/').pop()]); }catch(e){}
        return op.call(this);
      };
    """)
    pg = c.new_page()
    errs=[]
    pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
    pg.on("console", lambda m: errs.append(m.type+":"+m.text) if m.type=="error" else None)
    pg.goto(url); pg.wait_for_timeout(1200)
    pg.click('#screen-home .mode-card[data-mode="blank"]')
    pg.wait_for_timeout(3000)
    rep['played_after_start'] = pg.evaluate("() => window.__played")
    rep['screen'] = pg.evaluate("() => document.querySelector('.screen.active').id")
    ok = pg.evaluate("""() => { const st = window.__naeun.state; const q = st.questions[st.idx];
      const b = Array.from(document.querySelectorAll('#choices .choice')).find(x => x.textContent.trim() === q.answer);
      if(b){ b.click(); return q.pic ? q.pic.word : q.answer; } return null; }""")
    rep['answered_word'] = ok
    pg.wait_for_timeout(3500)
    pg.evaluate("() => window.__played = []")
    pg.click('#btnCharNext')
    pg.wait_for_timeout(2600)
    rep['played_after_next'] = pg.evaluate("() => window.__played")
    rep['prog'] = pg.evaluate("() => document.getElementById('progText').textContent")
    rep['errors'] = errs
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    b.close()
