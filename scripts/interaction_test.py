"""交互功能测试：目录浮层、色卡、印章、PNG 导出、键盘与移动端。"""
from pathlib import Path
import json

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_shots"
OUT.mkdir(exist_ok=True)
EXE = r"C:\Users\Hu\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
URL = "http://127.0.0.1:8765/"

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS" if cond else "FAIL"), name, "—", detail)


def desktop(p):
    browser = p.chromium.launch(executable_path=EXE)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(700)

    # ---- 卷首不应出现目录按钮 ----
    check("hero: toc toggle hidden", page.evaluate("getComputedStyle(document.querySelector('#tocToggle')).visibility") == "hidden")
    check("hero: meta not covered", page.evaluate("""() => {
        const tg = document.querySelector('#tocToggle');
        const cs = getComputedStyle(tg);
        if (cs.visibility === 'hidden' || Number(cs.opacity) === 0) return true;
        const m = document.querySelector('.hero-meta').getBoundingClientRect();
        const t = tg.getBoundingClientRect();
        return !(m.left < t.right && m.right > t.left && m.top < t.bottom && m.bottom > t.top);
    }"""))

    # ---- 首屏章节链接 ----
    page.locator('.hero-chapters a[href="#ch2"]').click()
    try:
        page.wait_for_function("Math.abs(document.querySelector('#ch2').getBoundingClientRect().top) < 2", timeout=6000)
    except Exception:
        pass
    check("hero link scrolls to ch2", page.evaluate("Math.abs(document.querySelector('#ch2').getBoundingClientRect().top) < 2"), str(page.evaluate("document.querySelector('#ch2').getBoundingClientRect().top")))
    check("toc toggle visible after scroll", page.evaluate("getComputedStyle(document.querySelector('#tocToggle')).visibility") == "visible")

    # ---- 色卡 ----
    page.locator('#nameStage').scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    page.locator('.swatch[data-swatch="haitang"]').click()
    page.wait_for_timeout(500)
    val = page.evaluate("""() => ({
        glyph: document.querySelector('#nameGlyph').textContent.trim(),
        glyphColor: getComputedStyle(document.querySelector('#nameGlyph')).color,
        no: document.querySelector('#nameNo').textContent.trim(),
        py: document.querySelector('#namePinyin').textContent.trim(),
        hex: document.querySelector('#nameHex').textContent.trim(),
        tag: document.querySelector('#nameTag').textContent.trim(),
        pressed: document.querySelector('.swatch[data-swatch="haitang"]').getAttribute('aria-pressed'),
        prev: document.querySelector('.swatch[data-swatch="chi"]').getAttribute('aria-pressed')
    })""")
    print(val)
    check("palette: name", val["glyph"] == "海棠红", val["glyph"])
    check("palette: hex", val["hex"] == "#D96272", val["hex"])
    check("palette: number", val["no"] == "10", val["no"])
    check("palette: aria", val["pressed"] == "true" and val["prev"] == "false")
    page.screenshot(path=str(OUT / "interact_palette.png"))

    # 再点一个
    page.locator('.swatch[data-swatch="jiang"]').click()
    val2 = page.evaluate("document.querySelector('#nameGlyph').textContent.trim() + '|' + document.querySelector('#nameHex').textContent.trim() + '|' + getComputedStyle(document.querySelector('#nameStage')).getPropertyValue('--sw').trim()")
    check("palette: second selection", val2 == "绛|#6E1B2A|#6E1B2A", val2)

    # ---- 目录面板 ----
    page.locator('#tocToggle').click()
    page.wait_for_timeout(500)
    check("toc: opens", page.evaluate("document.body.classList.contains('toc-open')"))
    check("toc: aria-expanded", page.get_attribute('#tocToggle', 'aria-expanded') == 'true')
    check("toc: panel visible", page.evaluate("getComputedStyle(document.querySelector('#tocPanel')).visibility") == "visible")
    page.screenshot(path=str(OUT / "interact_toc.png"))
    # 焦点陷阱：多次 Tab 后焦点仍在 panel 中
    inside = True
    for _ in range(12):
        page.keyboard.press('Tab')
        if not page.evaluate("document.querySelector('#tocPanel').contains(document.activeElement)"):
            inside = False
            break
    check("toc: focus trap works", inside)
    page.keyboard.press('Escape')
    page.wait_for_timeout(450)
    check("toc: Escape closes", page.evaluate("!document.body.classList.contains('toc-open')"))
    check("toc: aria-hidden after close", page.get_attribute('#tocPanel', 'aria-hidden') == 'true')
    check("toc: focus back on toggle", page.evaluate("document.activeElement === document.querySelector('#tocToggle')"))

    # 点击目录链接跳转
    page.locator('#tocToggle').click()
    page.wait_for_timeout(400)
    page.locator('#tocPanel a[href="#seal"]').click()
    page.wait_for_timeout(200)
    check("toc: link closes panel", page.evaluate("!document.body.classList.contains('toc-open')"))
    try:
        page.wait_for_function("Math.abs(document.querySelector('#seal').getBoundingClientRect().top) < 2", timeout=8000)
    except Exception:
        pass
    check("toc: link scrolls to seal", page.evaluate("Math.abs(document.querySelector('#seal').getBoundingClientRect().top) < 2"), str(page.evaluate("document.querySelector('#seal').getBoundingClientRect().top")))
    page.wait_for_timeout(600)
    page.screenshot(path=str(OUT / "interact_seal_initial.png"))

    # ---- 印章工坊 ----
    check("seal: initial 4 chars", page.locator('#sealInner .seal-char').count() == 4)
    check("seal: initial order", page.evaluate("[...document.querySelectorAll('#sealInner .seal-char')].map(e=>e.textContent).join('')") == "赤子之心")
    page.locator('#sealText').fill('平安')
    page.wait_for_timeout(300)
    check("seal: 2 chars", page.locator('#sealInner .seal-char').count() == 2)
    check("seal: data-count", page.get_attribute('#sealInner', 'data-count') == '2')
    page.locator('#stampBtn').click()
    page.wait_for_timeout(250)
    check("seal: stamped status", page.locator('#sealStatus').inner_text() == "已落印 01 次", page.locator('#sealStatus').inner_text())
    check("seal: is-stamping class", page.evaluate("document.querySelector('#sealPrint').classList.contains('is-stamping')"))
    page.wait_for_timeout(600)
    page.screenshot(path=str(OUT / "interact_seal_pingan.png"))

    # 切白文
    page.locator('input[name="sealStyle"][value="bai"]').check(force=True)
    page.wait_for_timeout(350)
    check("seal: bai style", page.evaluate("document.querySelector('#sealPrint').classList.contains('style-bai')"))
    page.screenshot(path=str(OUT / "interact_seal_bai.png"))

    # 5 字输入截为 4 字、去空白
    page.locator('#sealText').fill(' 赤 子 之 心 啊 ')
    page.wait_for_timeout(200)
    v = page.input_value('#sealText')
    check("seal: trim to 4 graphemes", v == "赤子之心", repr(v))

    # 空输入提交：提示、不落印
    page.locator('#sealText').fill('')
    page.wait_for_timeout(200)
    page.locator('#stampBtn').click()
    page.wait_for_timeout(200)
    check("seal: empty error hint", page.evaluate("document.querySelector('#sealHint').classList.contains('is-error')"))
    check("seal: empty does not stamp", page.locator('#sealStatus').inner_text() == "预览中", page.locator('#sealStatus').inner_text())

    # PNG 导出
    page.locator('#sealText').fill('赤子之心')
    page.wait_for_timeout(250)
    page.locator('input[name="sealStyle"][value="zhu"]').check(force=True)
    page.wait_for_timeout(250)
    with page.expect_download(timeout=20000) as dl:
        page.locator('#saveSeal').click()
    d = dl.value
    out = OUT / "seal-export.png"
    d.save_as(str(out))
    print("download:", d.suggested_filename, out.stat().st_size)
    check("seal: export filename", d.suggested_filename == "seal-赤子之心-zhu.png", d.suggested_filename)
    check("seal: export file exists", out.exists() and out.stat().st_size > 20000, str(out.stat().st_size))
    check("seal: export hint", "PNG" in page.locator('#sealHint').inner_text())

    # ---- 目录按钮在页尾不盖住列底 ----
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_timeout(700)
    overlap = page.evaluate("""() => {
        const t = document.querySelector('#tocToggle').getBoundingClientRect();
        const els = [...document.querySelectorAll('.colophon-foot a, .colophon-foot .brand-seal--footer, .colophon-foot .colophon-brand')];
        for (const el of els) {
            const r = el.getBoundingClientRect();
            if (r.left < t.right && r.right > t.left && r.top < t.bottom && r.bottom > t.top) return el.className || el.tagName;
        }
        return '';
    }""")
    check("footer: toggle does not cover colophon foot", overlap == "", overlap)

    check("no console errors (desktop)", len(errors) == 0, str(errors[:3]))
    browser.close()


def mobile(p):
    browser = p.chromium.launch(executable_path=EXE)
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(700)
    # 首屏：03 尚红链接不应被档（按钮隐藏）
    check("mobile hero: toc hidden", page.evaluate("getComputedStyle(document.querySelector('#tocToggle')).visibility") == "hidden")
    check("mobile hero: 4 chapter links visible", page.locator('.hero-chapters a').count() == 4 and page.locator('.hero-chapters a').last.is_visible())
    page.screenshot(path=str(OUT / "interact_mobile_hero.png"))

    page.evaluate("document.querySelector('#ch2').scrollIntoView()")
    page.wait_for_timeout(800)
    check("mobile: toc visible after scroll", page.evaluate("getComputedStyle(document.querySelector('#tocToggle')).visibility") == "visible")
    page.locator('#tocToggle').click()
    page.wait_for_timeout(500)
    check("mobile toc: opens", page.evaluate("document.body.classList.contains('toc-open')"))
    page.screenshot(path=str(OUT / "interact_mobile_toc.png"))
    page.locator('#tocClose').click()
    page.wait_for_timeout(400)
    check("mobile toc: closes", page.evaluate("!document.body.classList.contains('toc-open')"))

    # 色卡点击
    page.locator('#nameStage').scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.locator('.swatch[data-swatch="yanzhi"]').scroll_into_view_if_needed()
    page.locator('.swatch[data-swatch="yanzhi"]').click()
    page.wait_for_timeout(500)
    val = page.evaluate("document.querySelector('#nameGlyph').textContent.trim() + '|' + document.querySelector('#nameHex').textContent.trim()")
    check("mobile palette: click", val == "胭脂|#C2364E", val)
    page.screenshot(path=str(OUT / "interact_mobile_palette.png"))

    # 手机端无横向滚动
    check("mobile: no page horizontal overflow", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), str(page.evaluate("document.documentElement.scrollWidth")))

    # 印章
    page.evaluate("document.querySelector('#seal').scrollIntoView()")
    page.wait_for_timeout(700)
    page.locator('#sealText').fill('见红')
    page.wait_for_timeout(250)
    page.locator('#stampBtn').click()
    page.wait_for_timeout(500)
    check("mobile seal: chars", page.evaluate("[...document.querySelectorAll('#sealInner .seal-char')].map(e=>e.textContent).join('')") == "见红")
    check("mobile seal: hint", page.locator('#sealHint').inner_text().startswith("印已落纸"))
    page.screenshot(path=str(OUT / "interact_mobile_seal.png"))

    check("no console errors (mobile)", len(errors) == 0, str(errors[:3]))
    browser.close()


with sync_playwright() as p:
    desktop(p)
    mobile(p)

fails = [r for r in results if not r[1]]
print("\nTOTAL", len(results), "PASS", len(results) - len(fails), "FAIL", len(fails))
(OUT / "interaction_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
