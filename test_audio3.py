import json
from playwright.sync_api import sync_playwright
url = "file:///workspace/work/teenieping/index.html"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    c.add_init_script("""
      window.__log = [];
      const op = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function(){
        const el = this; const name = this.src.split('/').pop();
        window.__log.push([performance.now()|0, 'play', name]);
        el.addEventListener('ended', function(){ window.__log.push([performance.now()|0, 'end', name]); });
        return op.call(el);
      };
    """)
    pg = c.new_page()
    pg.goto(url); pg.wait_for_timeout(1000)
    pg.evaluate("() => window.__log = []")
    pg.click('#screen-home .mode-card[data-mode="blank"]')
    pg.wait_for_timeout(4200)
    w = pg.evaluate("() => window.__naeun.state.questions[window.__naeun.state.idx].pic.word")
    pg.evaluate("""() => { const st = window.__naeun.state; const q = st.questions[st.idx];
      const b = Array.from(document.querySelectorAll('#choices .choice')).find(x => x.textContent.trim() === q.answer);
      b.click(); }""")
    pg.wait_for_timeout(6000)
    pg.click('#btnCharNext')
    pg.wait_for_timeout(4000)
    log = pg.evaluate("() => window.__log")
    print("word:", w)
    for t, ev, n in log:
        print("%6d  %-5s %s" % (t, ev, n))
    b.close()
