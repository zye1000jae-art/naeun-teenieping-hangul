import sys, os, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
base = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8899/index.html'
root = sys.argv[2] if len(sys.argv)>2 else '.'
httpd=None
if base.startswith('http://127.0.0.1'):
    Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    socketserver.TCPServer.allow_reuse_address=True
    httpd = socketserver.TCPServer(("127.0.0.1", 8899), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
out=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={'width':420,'height':880}, device_scale_factor=2)
    errs=[]; reqs=[]
    pg.on('console', lambda m: errs.append((m.type, m.text)) if m.type in ('error',) else None)
    pg.on('pageerror', lambda e: errs.append(('pageerror', str(e))))
    pg.on('response', lambda r: reqs.append((r.status, r.url)))
    resp = pg.goto(base, wait_until='networkidle')
    print("HTTP:", resp.status if resp else None)
    print("title:", pg.title())
    pg.wait_for_timeout(1200)
    pg.screenshot(path='shot_home.png')
    print("--- resources")
    for s,u in reqs: print(s,u)
    print("--- console errors:", errs)
    info = pg.evaluate("""async () => {
      const out={};
      const m = document.querySelector('link[rel=manifest]');
      out.manifestHref = m ? m.href : null;
      if(m){ try{ const r = await fetch(m.href); out.manifestStatus=r.status; const j = await r.json(); out.manifestName=j.name; out.icons=j.icons.map(i=>i.src+' '+i.sizes); }catch(e){ out.manifestError=String(e);} }
      out.icons=[];
      for (const sel of ['link[rel="icon"]','link[rel="apple-touch-icon"]']){
        document.querySelectorAll(sel).forEach(async l=>{});
      }
      const links=[...document.querySelectorAll('link[rel="icon"], link[rel="apple-touch-icon"]')].map(l=>l.href);
      for(const h of links){ try{ const r=await fetch(h); out.icons.push(h.split('/').pop()+' '+r.status+' '+r.headers.get('content-type')); }catch(e){ out.icons.push(h+' ERR'); } }
      out.themeColor = document.querySelector('meta[name=theme-color]')?.content;
      out.appleTitle = document.querySelector('meta[name="apple-mobile-web-app-title"]')?.content;
      out.hasPlayBtn = !!document.querySelector('#app');
      return out;
    }""")
    import json; print(json.dumps(info, ensure_ascii=False, indent=1))
    b.close()
if httpd: httpd.shutdown()
