#!/usr/bin/env python3
"""티니핑 한글 첫 화면 검증 — 폰(390x844)·아이패드 가로(1024x768).

  python3 check_home.py before   # 현재 라이브 상태 측정 + 스크린샷
  python3 check_home.py live     # 배포 뒤 최종 검증 + downloads 스크린샷
  python3 check_home.py local    # 로컬 파일 미리보기
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

MODE = sys.argv[1] if len(sys.argv) > 1 else "live"
URL = {
    "before": "https://zye1000jae-art.github.io/naeun-teenieping-hangul/",
    "live": "https://zye1000jae-art.github.io/naeun-teenieping-hangul/",
    "local": "file:///workspace/work/teenieping/index.html",
}[MODE]
OUT = pathlib.Path("/workspace/downloads")
TMP = pathlib.Path("/workspace/work/teenieping/check")
TMP.mkdir(parents=True, exist_ok=True)

BROKEN_JS = """() => Array.from(document.images)
  .filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src') || i.className)"""

GEOM_JS = """() => {
  const de = document.documentElement;
  const grid = document.querySelector('#screen-home .mode-grid');
  const cards = Array.from(document.querySelectorAll('#screen-home .mode-card'));
  const g = grid ? grid.getBoundingClientRect() : null;
  return {
    viewport: [innerWidth, innerHeight],
    scroll: [de.scrollHeight, de.scrollWidth],
    docScrollTop: de.scrollTop,
    bodyOverflow: getComputedStyle(document.body).overflow,
    grid: g ? {x: Math.round(g.x), y: Math.round(g.y), w: Math.round(g.width), h: Math.round(g.height)} : null,
    cards: cards.map(c => {
      const r = c.getBoundingClientRect();
      const ico = c.querySelector('.ico');
      const ir = ico ? ico.getBoundingClientRect() : null;
      return {
        mode: c.dataset.mode,
        card: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)],
        ico: ir ? [Math.round(ir.width), Math.round(ir.height)] : null,
        label: (c.querySelector('.mtxt b') || {}).textContent || ''
      };
    }),
    ver: (document.querySelector('.ver-tag') || {}).textContent || ''
  };
}"""

report = {"mode": MODE, "shots": {}}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, vp, dsf, mobile in (("phone", {"width": 390, "height": 844}, 3, True),
                                  ("ipad", {"width": 1024, "height": 768}, 2, False)):
        ctx = b.new_context(viewport=vp, device_scale_factor=dsf, is_mobile=mobile,
                            has_touch=mobile, locale="ko-KR")
        pg = ctx.new_page()
        errs, fails = [], []
        pg.on("console", lambda m, e=errs: e.append(m.type + ":" + m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda ex, e=errs: e.append("pageerror:" + str(ex)))
        pg.on("requestfailed", lambda r, f=fails: f.append(r.url + " :: " + (r.failure or "")))
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(2000)
        # 서비스워커가 옛 캐시로 인덱스를 돌려주는 경우 대비 한 번 새로고침
        pg.reload(wait_until="load")
        pg.wait_for_timeout(2500)
        data = pg.evaluate(GEOM_JS)
        data["broken"] = pg.evaluate(BROKEN_JS)
        data["images"] = pg.evaluate("() => Array.from(document.images).map(i => [i.getAttribute('src'), i.naturalWidth, i.naturalHeight])")
        data["console"] = errs
        data["requestfailed"] = fails
        data["title"] = pg.title()
        shot = TMP / f"{MODE}_{name}.png"
        pg.screenshot(path=str(shot))
        if MODE == "live":
            dest = OUT / ("teenieping_v13_home.png" if name == "phone" else "teenieping_v13_ipad.png")
            pg.screenshot(path=str(dest))
            data["saved"] = str(dest)
        else:
            data["saved"] = str(shot)
        report[name] = data
        ctx.close()
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
