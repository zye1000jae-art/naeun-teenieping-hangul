import json
from playwright.sync_api import sync_playwright
url="file:///workspace/work/teenieping/index.html"
with sync_playwright() as p:
    b=p.chromium.launch(args=["--no-sandbox"]); c=b.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    pg=c.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1000)
    pg.click('#screen-home .mode-card[data-mode="blank"]'); pg.wait_for_timeout(2500)
    pg.evaluate("""() => { const st=window.__naeun.state; const q=st.questions[st.idx];
        const b=Array.from(document.querySelectorAll('#choices .choice')).find(x=>x.textContent.trim()===q.answer); b.click(); }""")
    pg.wait_for_timeout(3200)
    r={'char_open': pg.evaluate("() => document.getElementById('charOverlay').classList.contains('show')")}
    pg.go_back(); pg.wait_for_timeout(900)
    r['char_after_back']=pg.evaluate("() => document.getElementById('charOverlay').classList.contains('show')")
    r['screen']=pg.evaluate("() => document.querySelector('.screen.active').id")
    pg.wait_for_timeout(2000)
    r['prog']=pg.evaluate("() => document.getElementById('progText').textContent")
    # 도감 비우기 팝업: 도감에 캐릭터가 있으므로 열린다
    pg.go_back(); pg.wait_for_timeout(900)
    r['screen2']=pg.evaluate("() => document.querySelector('.screen.active').id")
    pg.click('#homeDex'); pg.wait_for_timeout(600)
    pg.click('#btnDexReset'); pg.wait_for_timeout(600)
    r['reset_open']=pg.evaluate("() => document.getElementById('resetOverlay').classList.contains('show')")
    pg.go_back(); pg.wait_for_timeout(700)
    r['reset_after_back']=pg.evaluate("() => document.getElementById('resetOverlay').classList.contains('show')")
    r['screen3']=pg.evaluate("() => document.querySelector('.screen.active').id")
    r['errors']=errs
    print(json.dumps(r, ensure_ascii=False, indent=1))
    b.close()
