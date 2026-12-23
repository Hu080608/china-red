from playwright.sync_api import sync_playwright
EXE = r"C:\Users\Hu\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    for url in ["http://127.0.0.1:8765/", "file:///D:/ds_workplace/china-red/index.html"]:
        pg = b.new_page(viewport={"width":1440,"height":900})
        errs=[]; pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(500)
        # force all lazy images to load by scrolling to bottom and back slowly
        h = pg.evaluate("document.documentElement.scrollHeight")
        for y in range(0, h, 700):
            pg.evaluate("y=>window.scrollTo(0,y)", y); pg.wait_for_timeout(40)
        pg.wait_for_timeout(600)
        out = pg.evaluate("""() => {
          const ids=[...document.querySelectorAll('[id]')].map(e=>e.id); const dup=ids.filter((x,i)=>ids.indexOf(x)!==i);
          const bad=[]; document.querySelectorAll('a[href^="#"]').forEach(a=>{const id=a.getAttribute('href').slice(1); if(id && !document.getElementById(id)) bad.push(a.getAttribute('href'));});
          const imgs=[...document.images].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0,w:i.naturalWidth,h:i.naturalHeight}));
          return {images: imgs.length, brokenImages: imgs.filter(i=>!i.ok), brokenAnchors: [...new Set(bad)], duplicateIds: dup, h1: document.querySelectorAll('h1').length, h2: [...document.querySelectorAll('h2')].map(h=>h.innerText.replace(/\\n/g,' ').slice(0,40)), fonts: document.fonts.status, scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth, height: document.documentElement.scrollHeight};
        }""")
        print("URL", url); print(out); print("console errors", errs)
        pg.close()
    b.close()
