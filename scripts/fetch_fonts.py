"""生成站点专用的 Noto 中文字体子集（按字符分块，从 Google Fonts 取 WOFF2）。

用法：python scripts/fetch_fonts.py
产物：assets/fonts/serif-XX.woff2 / sans-XX.woff2 / fonts.css
"""
from pathlib import Path
from urllib.parse import quote
import re

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"
FONT_DIR.mkdir(parents=True, exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

FAMILIES = {
    "serif": {"name": "Noto Serif SC", "weight": "200..900",
              "css": "Noto+Serif+SC:wght@200..900"},
    "sans": {"name": "Noto Sans SC", "weight": "100..900",
             "css": "Noto+Sans+SC:wght@100..900"},
}

CHUNK = 64


def collect_chars():
    text = ""
    for rel in ("index.html", "css/style.css", "js/main.js"):
        text += (ROOT / rel).read_text(encoding="utf-8")
    # 去掉空白与控制字符；去重排序，保证结果可复现
    chars = sorted(set(c for c in text if ord(c) >= 32 and c not in "\u200b\ufeff\u00a0"))
    return chars


def main():
    chars = collect_chars()
    # ASCII 用系统字体即可，但一并向 Google 请求也无妨；为减小体积，单独处理 ASCII 与 CJK
    ascii_chars = [c for c in chars if ord(c) < 0x2E80]
    cjk_chars = [c for c in chars if ord(c) >= 0x2E80]
    chunks = []
    # ASCII 单独成一块，其余按 64 字分块
    if ascii_chars:
        chunks.append("".join(ascii_chars))
    for i in range(0, len(cjk_chars), CHUNK):
        chunks.append("".join(cjk_chars[i:i + CHUNK]))

    blocks = []
    total_bytes = 0
    with sync_playwright() as p:
        req = p.request.new_context()
        for fam_key, fam in FAMILIES.items():
            idx = 0
            for chunk in chunks:
                idx += 1
                url = ("https://fonts.googleapis.com/css2?family=" + fam["css"]
                       + "&display=swap&text=" + quote(chunk, safe=""))
                r = req.get(url, headers={"User-Agent": UA})
                if r.status != 200:
                    print("CSS fail", fam_key, idx, r.status)
                    continue
                css = r.text()
                blocks_in = re.findall(r"@font-face\s*{[^}]+}", css)
                if not blocks_in:
                    print("no @font-face", fam_key, idx)
                    continue
                # 通常每个响应只有 1 个 face；若多出也一并保存
                for j, blk in enumerate(blocks_in):
                    m = re.search(r"src:\s*url\(([^)]+)\)", blk)
                    if not m:
                        continue
                    font_url = m.group(1).strip("'\"")
                    if font_url.startswith("//"):
                        font_url = "https:" + font_url
                    fname = f"{fam_key}-{idx:02d}{'' if j == 0 else '-' + str(j)}.woff2"
                    rr = req.get(font_url, headers={"User-Agent": UA})
                    if rr.status != 200:
                        print("font fail", fam_key, idx, rr.status)
                        continue
                    data = rr.body()
                    (FONT_DIR / fname).write_bytes(data)
                    total_bytes += len(data)
                    # 用本地路径替代远程 src；保留 weight / unicode-range
                    local = blk.replace(font_url, fname)
                    local = local.replace("</style>", "")
                    blocks.append(local.strip())
                    print(f"{fname:18s} {len(data)/1024:7.1f} KB  chars={len(chunk)}")
                    # 如有多个 face 但响应实际只给了一部分，不做额外处理

    header = ("/* 由 scripts/fetch_fonts.py 生成：Google Fonts 的 Noto Serif SC / Noto Sans SC\n"
              "   仅包含本站实际用到的字符；按 64 字分块以提高缓存命中。 */\n\n")
    (FONT_DIR / "fonts.css").write_text(header + "\n".join(blocks) + "\n", encoding="utf-8")
    print("faces:", len(blocks), "total bytes:", total_bytes,
          f"({total_bytes/1024/1024:.2f} MB)")


if __name__ == "__main__":
    main()
