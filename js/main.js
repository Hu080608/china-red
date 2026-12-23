/* ============================================================
   赤 · 一种颜色的一万年
   颜色志 CHROMA SINICA — VOL.01
   ============================================================ */
(function () {
  'use strict';

  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var supportsIO = 'IntersectionObserver' in window;

  /* ---------- 阅读进度 / 顶部导览 / 首屏视差 ---------- */
  var progressBar = $('#progressBar');
  var rail = $('#rail');
  var railLinks = $$('#rail a');
  var tocToggle = $('#tocToggle');
  var tocCount = $('#tocCount');
  var sections = $$('[data-nav]');
  var heroChar = $('#heroChar');
  var lastNav = null;
  var ticking = false;

  function setActiveSection(section) {
    if (!section || section === lastNav) return;
    lastNav = section;
    var id = section.id;
    railLinks.forEach(function (a) {
      var on = a.getAttribute('href') === '#' + id;
      a.classList.toggle('is-active', on);
      if (on) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
    if (section.dataset.toc && tocCount) tocCount.textContent = section.dataset.toc;
    if (rail) rail.classList.toggle('is-dark', section.dataset.tone === 'dark');
  }

  function onScroll() {
    ticking = false;

    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var y = window.scrollY || window.pageYOffset || 0;

    if (progressBar) {
      var p = max > 0 ? Math.min(1, Math.max(0, y / max)) : 0;
      progressBar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
    }

    // 目录按钮不在卷首出现：首屏已有章节索引，也避免盖住页脚的小字
    document.body.classList.toggle('toc-visible', y > window.innerHeight * 0.5);

    // 首屏巨字轻微上移
    if (heroChar) {
      if (!reduceMotion.matches && window.innerWidth > 720 && y < window.innerHeight * 1.1) {
        heroChar.style.transform = 'translate3d(0,' + (y * 0.2).toFixed(1) + 'px,0)';
      } else {
        heroChar.style.transform = '';
      }
    }

    // 取视口中线稍偏上的位置，找它落在哪一个章节里
    var probe = window.innerHeight * 0.45;
    var current = null;
    for (var i = 0; i < sections.length; i++) {
      var r = sections[i].getBoundingClientRect();
      if (r.top <= probe && r.bottom > probe) { current = sections[i]; break; }
    }
    if (current) setActiveSection(current);
  }

  function requestScrollTick() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(onScroll);
  }

  window.addEventListener('scroll', requestScrollTick, { passive: true });
  window.addEventListener('resize', requestScrollTick);
  onScroll();

  /* ---------- 滚动揭示 ---------- */
  var revealItems = $$('[data-reveal]');
  if (supportsIO && !reduceMotion.matches) {
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-inview');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    revealItems.forEach(function (el) { revealObserver.observe(el); });
  } else {
    revealItems.forEach(function (el) { el.classList.add('is-inview'); });
  }

  // 如果浏览器在加载后恢复滚动位置，把已经进入视口的元素补上
  window.addEventListener('load', function () {
    window.setTimeout(function () {
      revealItems.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.top < window.innerHeight * 0.95 && r.bottom > 0) el.classList.add('is-inview');
      });
    }, 120);
  });

  /* ---------- 目录浮层 ---------- */
  var tocPanel = $('#tocPanel');
  var tocClose = $('#tocClose');
  var lastFocus = null;

  function getTocFocusable() {
    return $$('a[href], button:not([disabled])', tocPanel).filter(function (el) {
      return el.offsetWidth > 0 && el.offsetHeight > 0;
    });
  }

  function openToc() {
    if (!tocPanel) return;
    lastFocus = document.activeElement;
    document.body.classList.add('toc-open');
    tocPanel.setAttribute('aria-hidden', 'false');
    tocToggle.setAttribute('aria-expanded', 'true');
    var focusables = getTocFocusable();
    var focusTarget = focusables.length ? focusables[0] : tocClose;
    // 等浮层完成可见性样式切换后再移入焦点，否则 focus() 会落空
    if (focusTarget) window.requestAnimationFrame(function () {
      if (document.body.classList.contains('toc-open')) focusTarget.focus({ preventScroll: true });
    });
  }

  function closeToc(returnFocus) {
    if (!tocPanel || !document.body.classList.contains('toc-open')) return;
    document.body.classList.remove('toc-open');
    tocPanel.setAttribute('aria-hidden', 'true');
    tocToggle.setAttribute('aria-expanded', 'false');
    if (returnFocus !== false) {
      if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus({ preventScroll: true });
      else tocToggle.focus({ preventScroll: true });
    }
  }

  if (tocToggle && tocPanel) {
    tocToggle.addEventListener('click', openToc);
    if (tocClose) tocClose.addEventListener('click', function () { closeToc(true); });

    tocPanel.addEventListener('click', function (e) {
      var link = e.target.closest ? e.target.closest('a[href^="#"]') : null;
      if (link) closeToc(false);
    });

    document.addEventListener('keydown', function (e) {
      if (!document.body.classList.contains('toc-open')) return;
      if (e.key === 'Escape') {
        e.preventDefault();
        closeToc(true);
        return;
      }
      if (e.key === 'Tab') {
        var focusables = getTocFocusable();
        if (!focusables.length) return;
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    });
  }

  /* ---------- 第二章 · 十二种红 ---------- */
  var palette = {
    chi: {
      name: '赤', pinyin: 'chì', en: 'RED · FIRE', hex: '#C9251C', tag: '总名 · 火光',
      desc: '最早是火光的红。后来成为南方的颜色，也成为这片色谱的总名。'
    },
    zhu: {
      name: '朱', pinyin: 'zhū', en: 'VERMILION', hex: '#E0412A', tag: '矿物 · 朱砂',
      desc: '朱砂的红。比赤更亮，曾是最贵重的颜料与染料，也被古人视为最纯正的红。'
    },
    dan: {
      name: '丹', pinyin: 'dān', en: 'CINNABAR', hex: '#B8372A', tag: '矿物 · 丹砂',
      desc: '朱砂的另一个名字。从丹砂中炼出的红，带着方士炉火与画师碟子的温度。'
    },
    jiang: {
      name: '绛', pinyin: 'jiàng', en: 'DEEP RED', hex: '#6E1B2A', tag: '深色 · 丝帛',
      desc: '深红。汉代以后，常被用来写朝服与帷帐——是一种有分寸的热烈。'
    },
    fei: {
      name: '绯', pinyin: 'fēi', en: 'PALE RED', hex: '#E46673', tag: '浅色 · 丝帛',
      desc: '《说文》说：“绯，帛赤色也。”浅一些的红，原是丝帛染出的颜色。'
    },
    yin: {
      name: '殷', pinyin: 'yīn', en: 'DARK RED', hex: '#5B1620', tag: '暗色 · 凝血',
      desc: '暗红，红里带着黑。像凝固的血；也像一场盛大礼乐落幕后的余音。'
    },
    zhe: {
      name: '赭', pinyin: 'zhě', en: 'OCHRE RED', hex: '#9A4D36', tag: '土色 · 赤铁矿',
      desc: '赤铁矿的颜色，偏褐的红。岩画与彩陶上，最早落下的笔触之一。'
    },
    qian: {
      name: '茜', pinyin: 'qiàn', en: 'MADDER', hex: '#B22F3F', tag: '草染 · 茜草',
      desc: '用茜草根染出的红。草木以身入色，让红有了植物的气息。'
    },
    yanzhi: {
      name: '胭脂', pinyin: 'yān zhi', en: 'ROUGE', hex: '#C2364E', tag: '妆色 · 红蓝花',
      desc: '红蓝花捣汁、和粉而成。红从礼器走向面颊，成了一个人的气色。'
    },
    haitang: {
      name: '海棠红', pinyin: 'hǎi táng hóng', en: 'CRABAPPLE', hex: '#D96272', tag: '花色 · 海棠',
      desc: '海棠花瓣的淡红。宋词里的一层春色，明亮、温柔，有一点甜。'
    },
    zao: {
      name: '枣红', pinyin: 'zǎo hóng', en: 'JUJUBE', hex: '#7E2C25', tag: '果色 · 枣',
      desc: '像熟透的枣子，沉而暖。是许多长辈衣橱里最熟悉的那种红。'
    },
    zhusha: {
      name: '朱砂红', pinyin: 'zhū shā hóng', en: 'CINNABAR RED', hex: '#BE2620', tag: '矿物 · 朱砂',
      desc: '矿石研成粉，红得浓、沉，不易褪。它几乎是“中国红”最古老的一种底色。'
    }
  };

  var swatches = $$('.swatch');
  var nameStage = $('#nameStage');
  var nameGlyph = $('#nameGlyph');
  var nameWatermark = $('#nameWatermark');
  var nameNo = $('#nameNo');
  var nameHex = $('#nameHex');
  var namePinyin = $('#namePinyin');
  var nameTag = $('#nameTag');
  var nameDesc = $('#nameDesc');
  var nameEn = $('#nameEn');
  var nameRgb = $('#nameRgb');

  function hexToRgb(hex) {
    var h = hex.replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var n = parseInt(h, 16);
    return [ (n >> 16) & 255, (n >> 8) & 255, n & 255 ];
  }

  function selectSwatch(button, animate) {
    var key = button.getAttribute('data-swatch');
    var item = palette[key];
    if (!item) return;

    swatches.forEach(function (b) {
      var on = b === button;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });

    if (nameStage) nameStage.style.setProperty('--sw', item.hex);
    if (nameGlyph) {
      nameGlyph.textContent = item.name;
      nameGlyph.style.color = item.hex;
      if (animate) {
        nameGlyph.classList.remove('is-changing');
        // 强制重排，让动画可以重复触发
        void nameGlyph.offsetWidth;
        nameGlyph.classList.add('is-changing');
      }
    }
    if (nameWatermark) {
      nameWatermark.textContent = item.pinyin;
      nameWatermark.style.color = item.hex;
    }
    if (nameNo) {
      var idx = swatches.indexOf(button) + 1;
      nameNo.textContent = (idx < 10 ? '0' : '') + idx;
    }
    if (nameHex) nameHex.textContent = item.hex;
    if (namePinyin) namePinyin.textContent = item.pinyin;
    if (nameTag) nameTag.textContent = item.tag;
    if (nameDesc) nameDesc.textContent = item.desc;
    if (nameEn) nameEn.textContent = item.en;
    if (nameRgb) {
      var rgb = hexToRgb(item.hex);
      nameRgb.textContent = 'RGB ' + rgb.join(' / ');
    }
  }

  swatches.forEach(function (button) {
    button.addEventListener('click', function () { selectSwatch(button, true); });
  });

  /* ---------- 尾声 · 印章工坊 ---------- */
  var sealForm = $('#sealForm');
  var sealInput = $('#sealText');
  var sealPrint = $('#sealPrint');
  var sealInner = $('#sealInner');
  var sealStatus = $('#sealStatus');
  var sealHint = $('#sealHint');
  var saveSealBtn = $('#saveSeal');
  var stampCount = 0;
  var sealStyle = 'zhu';

  function getSealChars() {
    if (!sealInput) return [];
    return Array.from(sealInput.value.replace(/\s+/g, '')).slice(0, 4);
  }

  function getSealStyle() {
    var checked = document.querySelector('input[name="sealStyle"]:checked');
    return checked ? checked.value : 'zhu';
  }

  function setSealMsg(text, tone) {
    if (!sealHint) return;
    sealHint.textContent = text;
    sealHint.classList.remove('is-ok', 'is-error');
    if (tone) sealHint.classList.add('is-' + tone);
  }

  function renderSealFromInput(resetStatus) {
    if (!sealInner) return;
    var chars = getSealChars();
    var show = chars.length ? chars : ['印'];
    sealInner.dataset.count = String(show.length);
    sealInner.innerHTML = '';
    show.forEach(function (ch) {
      var span = document.createElement('span');
      span.className = 'seal-char';
      span.textContent = ch;
      sealInner.appendChild(span);
    });
    if (sealPrint) sealPrint.classList.toggle('is-empty', chars.length === 0);
    if (resetStatus) {
      if (sealStatus) sealStatus.textContent = '预览中';
      setSealMsg('按下「落印」，让这枚红留在纸上。', '');
    }
  }

  function applySealStyle() {
    sealStyle = getSealStyle();
    if (!sealPrint) return;
    sealPrint.classList.toggle('style-zhu', sealStyle === 'zhu');
    sealPrint.classList.toggle('style-bai', sealStyle === 'bai');
  }

  if (sealInput) {
    var sealInputComposing = false;
    var sanitizeSealInput = function () {
      // 去掉空白，并按「字」而不是 UTF-16 单元限制为四个
      var clean = Array.from(sealInput.value.replace(/\s+/g, '')).slice(0, 4).join('');
      if (clean !== sealInput.value) sealInput.value = clean;
      renderSealFromInput(true);
    };
    sealInput.addEventListener('compositionstart', function () { sealInputComposing = true; });
    sealInput.addEventListener('compositionend', function () {
      sealInputComposing = false;
      sanitizeSealInput();
    });
    sealInput.addEventListener('input', function (e) {
      if (sealInputComposing || (e && e.isComposing)) return;
      sanitizeSealInput();
    });
  }

  $$('input[name="sealStyle"]').forEach(function (radio) {
    radio.addEventListener('change', function () {
      applySealStyle();
      if (sealStatus) sealStatus.textContent = '预览中';
      setSealMsg('印式已换。按下「落印」，再留一次红。', '');
    });
  });

  function stampSeal() {
    var chars = getSealChars();
    if (!chars.length) {
      setSealMsg('先写下一两个字，再把印按下去。', 'error');
      sealInput.focus();
      return false;
    }
    stampCount += 1;
    if (sealStatus) sealStatus.textContent = '已落印 ' + (stampCount < 10 ? '0' : '') + stampCount + ' 次';
    setSealMsg('印已落纸。可以再按一次，或把它存成图片。', 'ok');
    if (sealPrint) {
      sealPrint.classList.remove('is-stamping');
      void sealPrint.offsetWidth;
      sealPrint.classList.add('is-stamping');
    }
    return true;
  }

  if (sealForm) {
    sealForm.addEventListener('submit', function (e) {
      e.preventDefault();
      stampSeal();
    });
  }

  /* ---------- 印章导出 PNG ---------- */
  function mulberry32(seed) {
    var a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function stringSeed(s) {
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function drawSealToCanvas(canvas, chars, style) {
    var S = 900;
    canvas.width = S;
    canvas.height = S;
    var ctx = canvas.getContext('2d');
    var PAPER = '#F7F0E4';
    var RED = '#C9251C';

    // 纸底
    ctx.fillStyle = PAPER;
    ctx.fillRect(0, 0, S, S);

    var frame = 47;
    var innerX = 100;
    var innerY = 100;
    var innerW = 700;

    if (style === 'bai') {
      // 白文：红底，白（纸）字
      ctx.fillStyle = RED;
      ctx.fillRect(frame, frame, S - frame * 2, S - frame * 2);
    } else {
      // 朱文：红框，红字
      ctx.strokeStyle = RED;
      ctx.lineWidth = 46;
      ctx.strokeRect(frame + 23, frame + 23, S - (frame + 23) * 2, S - (frame + 23) * 2);
    }

    ctx.fillStyle = style === 'bai' ? PAPER : RED;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    var n = chars.length;
    var fpx = function (frac) { return Math.round(S * frac); };

    // 与网页端一致的印章字序：先右列，自上而下，再左列
    function put(ch, x, y, size, weight) {
      ctx.font = (weight || 900) + ' ' + size + 'px "Noto Serif SC", "Songti SC", "STSong", "SimSun", serif';
      ctx.fillText(ch, x, y + size * 0.035);
    }

    if (n === 1) {
      put(chars[0], S / 2, S / 2, fpx(0.562), 900);
    } else if (n === 2) {
      put(chars[0], innerX + innerW * 0.75, S / 2, fpx(0.32), 900);
      put(chars[1], innerX + innerW * 0.25, S / 2, fpx(0.32), 900);
    } else if (n === 3) {
      put(chars[0], innerX + innerW * 0.75, innerY + innerW * 0.25, fpx(0.245), 900);
      put(chars[1], innerX + innerW * 0.75, innerY + innerW * 0.75, fpx(0.245), 900);
      put(chars[2], innerX + innerW * 0.25, S / 2, fpx(0.335), 900);
    } else {
      var xs = [0.75, 0.25];
      var cn = ['0', '0'];
      for (var i = 0; i < 4; i++) {
        var col = i < 2 ? 0 : 1;
        var row = i % 2;
        var cx = innerX + innerW * (col === 0 ? 0.75 : 0.25);
        var cy = innerY + innerW * (row === 0 ? 0.25 : 0.75);
        put(chars[i], cx, cy, fpx(0.3), 900);
      }
    }

    // 墨迹肌理：用纸色作极细小的“漏白”，让这一方印不那么机械
    var rand = mulberry32(stringSeed(chars.join('') + style));
    var x, y, r, a, k;
    for (k = 0; k < 2200; k++) {
      x = rand() * S;
      y = rand() * S;
      r = 0.35 + rand() * 1.55;
      a = 0.12 + rand() * 0.68;
      ctx.globalAlpha = a;
      ctx.fillStyle = PAPER;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
    // 几道极细的擦痕
    for (k = 0; k < 22; k++) {
      var sx = 90 + rand() * 720;
      var sy = 90 + rand() * 720;
      var len = 3 + rand() * 12;
      ctx.globalAlpha = 0.3 + rand() * 0.35;
      ctx.strokeStyle = PAPER;
      ctx.lineWidth = 0.5 + rand() * 1.3;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.lineTo(sx + len, sy + (rand() - 0.5) * 3);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;

    // 四角轻微磨损
    ctx.fillStyle = PAPER;
    for (k = 0; k < 40; k++) {
      var corner = Math.floor(rand() * 4);
      var cx0 = corner % 2 === 0 ? 42 + rand() * 22 : S - 42 - rand() * 22;
      var cy0 = corner < 2 ? 42 + rand() * 22 : S - 42 - rand() * 22;
      ctx.globalAlpha = 0.28 + rand() * 0.45;
      ctx.beginPath();
      ctx.arc(cx0, cy0, 1.2 + rand() * 3.4, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  function saveSealAsPng() {
    var chars = getSealChars();
    if (!chars.length) {
      setSealMsg('先写下一两个字，再把它存成图片。', 'error');
      sealInput.focus();
      return;
    }
    var style = getSealStyle();
    var canvas = document.createElement('canvas');
    try {
      drawSealToCanvas(canvas, chars, style);
    } catch (err) {
      setSealMsg('这次没能生成图片，请再试一次。', 'error');
      return;
    }

    function download() {
      var safe = chars.join('').replace(/[\\/:*?"<>|]/g, '') || 'seal';
      canvas.toBlob(function (blob) {
        if (!blob) {
          setSealMsg('这次没能生成图片，请再试一次。', 'error');
          return;
        }
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = 'seal-' + safe + '-' + style + '.png';
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
        setSealMsg('已生成 900 × 900 的 PNG，就在你的下载文件夹里。', 'ok');
        if (sealStatus) sealStatus.textContent = '已存图';
      }, 'image/png');
    }

    if (document.fonts && document.fonts.load) {
      Promise.all([
        document.fonts.load('900 300px "Noto Serif SC"'),
        document.fonts.ready
      ]).then(function () {
        // 字体载入后重新绘制一次，避免导出图落在回退字体上
        drawSealToCanvas(canvas, chars, style);
        download();
      }).catch(download);
    } else {
      download();
    }
  }

  if (saveSealBtn) saveSealBtn.addEventListener('click', saveSealAsPng);

  // 初始化
  applySealStyle();
  renderSealFromInput(false);
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    // 静态内容保持可读；交互本身不受影响
  }
})();
