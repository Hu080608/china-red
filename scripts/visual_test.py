"""逐屏截图与基础检查（桌面 + 手机）。"""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_shots"
OUT.mkdir(exist_ok=True)
EXE = r"C:\Users\Hu\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
URL = "http://127.0.0.1:8765/"


def run(p, name, width, height, step=0.88):
    browser = p.chromium.launch(executable_path=EXE)
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    page = ctx.new_page()
    errors, failed = [], []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
    page.on("requestfailed", lambda r: failed.append(r.url + " :: " + str(r.failure)))
    resp = page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(600)
    try:
        page.evaluate("document.fonts.ready")
    except Exception as e:
        print("fonts ready:", e)
    page.wait_for_timeout(300)

    info = page.evaluate("""() => ({
        title: document.title,
        height: document.documentElement.scrollHeight,
        width: window.innerWidth,
        scrollWidth: document.documentElement.scrollWidth,
        fonts: document.fonts.status,
        serifLoaded: document.fonts.check('900 100px "Noto Serif SC"', '赤'),
        sansLoaded: document.fonts.check('500 16px "Noto Sans SC"', '颜色志'),
        faces: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight + ' ' + f.unicodeRange.slice(0, 30)).slice(0, 8)
    })""")
    print(name, info)

    page.screenshot(path=str(OUT / f"{name}_00.png"))
    idx = 0
    y = 0
    while True:
        y += int(height * step)
        page.evaluate("y => window.scrollTo(0, y)", y)
        page.wait_for_timeout(650)
        idx += 1
        page.screenshot(path=str(OUT / f"{name}_{idx:02d}.png"))
        cur = page.evaluate("window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2")
        if cur or idx > 40:
            break

    # 回到顶部后做整页截图
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(700)
    # 触发全部 reveal，再等待
    for _ in range(0, idx + 1):
        pass
    page.screenshot(path=str(OUT / f"{name}_full.png"), full_page=True)

    # 横向溢出的元素
    overs = page.evaluate("""() => {
        const w = document.documentElement.clientWidth;
        const out = [];
        document.querySelectorAll('body *').forEach(el => {
            const r = el.getBoundingClientRect();
            if (r.width > 0 && (r.right > w + 2 || r.left < -2) && getComputedStyle(el).position !== 'fixed') {
                out.push((el.tagName + '.' + (el.className && el.className.baseVal !== undefined ? '' : el.className)).slice(0, 70) + ' L' + Math.round(r.left) + ' R' + Math.round(r.right) + ' W' + Math.round(r.width));
            }
        });
        return out.slice(0, 30);
    }""")
    print("overflow:", overs)
    print("console errors:", errors[:20])
    print("failed requests:", failed[:20])
    page.wait_for_timeout(200)
    browser.close()


with sync_playwright() as p:
    run(p, "desktop", 1440, 900, 0.86)
    run(p, "mobile", 390, 844, 0.86)
