# 赤 · 一种颜色的一万年

> 颜色志 CHROMA SINICA · VOL. 01

一部关于“中国红”的滚动式长页编辑设计。以 Readymag 长页《隐形家务》的叙事节奏与版式手法为参照，重新写了一篇红色主题的原创内容：从山顶洞人的赤铁矿粉、朱砂与朱漆，到十二种带名字的红、五行与礼俗里的红，再到今天的中国红。

页面为纯静态实现（HTML + CSS + 原生 JavaScript），无构建步骤、无运行时依赖，所有字体与图片均随项目本地提供。

**在线预览：<https://hu080608.github.io/china-red/>**（GitHub Pages）

![卷首预览](preview.png)

## 预览

- 在线访问：[https://hu080608.github.io/china-red/](https://hu080608.github.io/china-red/)
- 直接双击打开 [`index.html`](index.html) 即可（已用 `file://` 在 Chromium 中验证，字体、图片与交互均正常）。
- 或在本目录启动一个静态服务器：

  ```powershell
  python -m http.server 8000
  # 打开 http://127.0.0.1:8000/
  ```

## 页面内容

| 段落 | 内容 |
| --- | --- |
| 卷首 | 巨幅“赤”字以剔红漆盒为字纹；章节索引、随笔信息、竖排题记 |
| 序 | “如果只能选一种颜色来讲述中国” |
| 01 从矿石里取火 | 山顶洞人赤铁矿粉 → 彩陶 → 甲骨朱书 → 敦煌壁画；朱砂档案卡 + 漆盒大图 + 朱漆时间线 |
| 02 红的十二个名字 | 十二种传统红色的**可点击色卡**；点选切换巨型色名、拼音、释义、HEX / RGB |
| 03 为什么是红 | 火 / 礼 / 喜 三重解释；手绘感五行五方五色 SVG；红漆家具；灯笼；夜色间奏 |
| 04 今天的红 | 朱砂红 / 春联红 / 宫墙红 / 灯笼红 四种取样；图像拼贴 |
| 尾声 · 印章工坊 | 输入 1–4 个汉字，选朱文 / 白文，落印并导出 900×900 PNG |
| 结语 | “愿你的日子，常有红。” + 引文、延伸阅读与图片署名 |

## 交互细节

- **阅读进度**：顶部细红线的滚动进度；右侧章节轨自动高亮当前章节。
- **目录**：左下角悬浮目录按钮。位移超过首屏一半后出现（避免遮住卷首信息）；打开后为全屏目录，支持焦点圈定、`Esc` 关闭、点击锁定滚动，关闭后焦点回到按钮。
- **十二色卡**：12 个按钮均支持键盘与 `aria-pressed`；点选时同步更新色卡舞台的底色、字形、水印拼音、编号、色值、释义与 RGB；舞台在桌面端 sticky 跟随。
- **跑马灯字带**：CSS 无缝滚动，`prefers-reduced-motion` 下自动静止。
- **印章工坊**：中英文输入法下按“字”计（去除空白，最多 4 字）；支持落印动画、落印次数、朱文 / 白文切换；Canvas 合成带斑驳印泥质感的 900×900 PNG 并下载。空白输入不会落印，只给出提示。
- **入场与滚动**：`IntersectionObserver` 的渐显 / 位移节奏、进度与章节轨的 rAF 更新；`prefers-reduced-motion` 下关闭动效。
- **响应式**：1440 桌面与 390 手机两套排版；手机端两列色卡、单列章节、印章工坊纵向排列，无横向溢出。

## 目录

```text
china-red/
├─ index.html              单页正文（716 行）
├─ css/style.css           全部样式与响应式（约 2,680 行）
├─ js/main.js              阅读进度 / 目录 / 色卡 / 印章 / 出场动效
├─ assets/
│  ├─ favicon.svg
│  ├─ fonts/               Noto Serif SC + Noto Sans SC 子集（28 个 woff2，约 0.61 MB）
│  └─ images/              8 张文物 / 灯笼照片 + 1 张印章（均为 Public Domain / CC）
├─ scripts/
│  ├─ fetch_fonts.py       按页面实际用字从 Google Fonts 抓取并切分字体子集
│  ├─ visual_test.py       桌面 / 手机逐屏截图 + 字体、溢出、控制台检查
│  ├─ interaction_test.py  43 项交互断言（Playwright）
│  └─ audit_static.py      图片、锚点、重复 id、file:// 打开检查
├─ preview.png             卷首截图（1440×900）
├─ .nojekyll               GitHub Pages：跳过 Jekyll，原样托管静态文件
├─ .gitignore              忽略测试产物 _shots/ 与 __pycache__/
└─ README.md
```

测试脚本会把逐屏截图与导出样例写入 `_shots/`（该目录不随仓库提交，运行测试后会重新生成）。

## 测试

在本目录启动 `python -m http.server 8765` 后运行（脚本里的预览地址为 `http://127.0.0.1:8765/`）：

```powershell
python scripts/interaction_test.py   # 43 PASS / 0 FAIL
python scripts/visual_test.py        # 1440×900 → 22 屏；390×844 → 23 屏
python scripts/audit_static.py       # 10/10 图片加载；0 坏锚点；0 重复 id
```

验收状态（2026-12-23）：

- 交互测试 **43 PASS / 0 FAIL**（桌面 + 手机；含目录焦点圈、Esc、滚动锁定、色卡切换、印章字序、空输入、四字截断、PNG 导出 900×900 / 138,310 bytes）。
- 视觉测试：1440×900 与 390×844 均 `fonts: loaded`、无横向溢出、无 console error、无请求失败。
- 静态审计：10 张图片全部加载；无坏锚点、无重复 id、`h1` 唯一；`file://` 与 HTTP 打开一致。
- `prefers-reduced-motion` 下跑马灯停止且只保留一条字轨。

## 字体与图片

- **Noto Serif SC / Noto Sans SC**：由 Google Fonts 以 `text=` 字符子集方式获取，SIL Open Font License 1.1。`fonts.css` 中保留各子集的 `unicode-range`。若改动了页面文案，请重跑 `python scripts/fetch_fonts.py`，否则新增汉字会回退到系统字体。
- **图片**：全部来自 Wikimedia Commons，具体作者、许可与原始页面均列于页脚“图片”一栏；照片许可包括 CC0 / Public Domain / CC BY 2.0 / CC BY-SA 2.0 / CC BY-SA 3.0。
- **版式说明**：页脚注明“版式致意 Readymag 长页《隐形家务》”；章节节奏、竖排标题、圈注与大留白属形式参照，文字、数据图形、配色与印章工具为本项目原创。

## 内容校订注记

- 《礼记·月令》引文采用原文“孟夏之月……其日丙丁，其帝炎帝，其神祝融。”，不采用网络流传的“其色赤”增补本；正文的五行五方五色对应另据通行五行学说表述。
- 朱砂仅表述为“颜料”（不写作“染料”）。
- “中国红”未给出唯一官方色号——页面明确写明其标准色号并非唯一，十二色卡及四种取样色值均标明为屏幕近似值 / 示意。
