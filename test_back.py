from playwright.sync_api import sync_playwright
import json, time
url = "file:///workspace/work/teenieping/index.html"
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    c = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = c.new_page()
    errs=[]
    pg.on("console", lambda m: errs.append(m.type+":"+m.text) if m.type=="error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror:"+str(e)))
    pg.goto(url); pg.wait_for_timeout(1200)
    cur = lambda: pg.evaluate("() => document.querySelector('.screen.active').id")
    rep['start'] = cur(); rep['depth'] = pg.evaluate("() => history.length")

    # 1) 놀이 시작 → 뒤로가기
    pg.click('#screen-home .mode-card[data-mode="blank"]'); pg.wait_for_timeout(2400)
    rep['after_start'] = cur()
    pg.go_back(); pg.wait_for_timeout(600)
    rep['after_back1'] = cur()

    # 2) 도감 → 뒤로가기
    pg.click('#homeDex'); pg.wait_for_timeout(500)
    rep['dex'] = cur()
    pg.go_back(); pg.wait_for_timeout(500)
    rep['after_back2'] = cur()

    # 3) 미로 놀이 중 ✕ 버튼으로 닫기 → history 정리 확인
    pg.click('#screen-home .mode-card[data-mode="maze"]'); pg.wait_for_timeout(2400)
    rep['maze'] = cur()
    pg.click('#btnClose'); pg.wait_for_timeout(700)
    rep['after_close_x'] = cur()
    rep['depth_after_x'] = pg.evaluate("() => history.length")
    # 이 상태에서 뒤로가기 → 앱은 첫 화면 유지(또는 이동), 오류 없어야
    pg.go_back(); pg.wait_for_timeout(500)
    rep['after_back3'] = pg.evaluate("() => document.querySelector('.screen.active') ? document.querySelector('.screen.active').id : 'gone'")

    # 4) 캐릭터 팝업이 뜨는지 (퀴즈 정답) → 뒤로가기
    pg.goto(url); pg.wait_for_timeout(1000)
    pg.click('#screen-home .mode-card[data-mode="blank"]'); pg.wait_for_timeout(2400)
    # 정답 버튼 찾아 클릭
    ok = pg.evaluate("""() => {
      const st = window.__naeun.state;
      const q = st.questions[st.idx];
      const btns = Array.from(document.querySelectorAll('#choices .choice'));
      const b = btns.find(x => x.textContent.trim() === q.answer);
      if(b){ b.click(); return true; } return false; }""")
    pg.wait_for_timeout(1600)
    rep['answered'] = ok
    rep['char_open'] = pg.evaluate("() => document.getElementById('charOverlay').classList.contains('show')")
    pg.go_back(); pg.wait_for_timeout(700)
    rep['char_after_back'] = pg.evaluate("() => document.getElementById('charOverlay').classList.contains('show')")
    rep['screen_after_char_back'] = cur()
    rep['errors'] = errs
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    b.close()
