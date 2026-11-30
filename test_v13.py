import json, time
from playwright.sync_api import sync_playwright
url = "file:///workspace/work/teenieping/index.html"
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = c.new_page()
    errs=[]; reqs=[]
    pg.on("console", lambda m: errs.append(m.type+":"+m.text) if m.type=="error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
    pg.on("request", lambda r: reqs.append(r.url.split('/')[-1]) if '/audio/' in r.url else None)
    pg.goto(url); pg.wait_for_timeout(1200)
    cur = lambda: pg.evaluate("() => document.querySelector('.screen.active').id")

    t0 = time.time()
    pg.click('#screen-home .mode-card[data-mode="blank"]')
    pg.wait_for_timeout(300)
    rep['t03'] = (cur(), round(time.time()-t0,2))
    pg.wait_for_timeout(2200)
    rep['after_mode_audio'] = cur()
    rep['speak_btn_gone'] = pg.evaluate("() => !document.getElementById('btnSpeakWord')")
    rep['audio_reqs_1'] = reqs[:6]
    # 정답 클릭
    ok = pg.evaluate("""() => { const st = window.__naeun.state; const q = st.questions[st.idx];
      const b = Array.from(document.querySelectorAll('#choices .choice')).find(x => x.textContent.trim() === q.answer);
      if(b){ b.click(); return q.pic ? q.pic.word : q.answer; } return null; }""")
    rep['answered_word'] = ok
    pg.wait_for_timeout(3000)
    rep['char_open'] = pg.evaluate("() => document.getElementById('charOverlay').classList.contains('show')")
    rep['audio_reqs_2'] = reqs[:12]
    # 다음 문제
    pg.click('#btnCharNext'); pg.wait_for_timeout(300)
    rep['right_after_next'] = pg.evaluate("() => document.querySelector('#promptCard .p-label') ? document.querySelector('#progText').textContent : 'none'")
    pg.wait_for_timeout(2200)
    rep['prog_after'] = pg.evaluate("() => document.getElementById('progText').textContent")
    rep['errors'] = errs
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    b.close()
