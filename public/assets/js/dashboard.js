/* hungyi-tw.net — /dashboard 的行為與資料層
   ==========================================================================
   這一頁與個人網站脫鉤，不載入 site.js，所以語言／主題切換也在這裡處理。
   沒有這個檔案頁面仍可用：預設中文、跟隨系統主題、連結全部可點。

   目前是靜態模式（API_BASE = null）：三個資料面板顯示空狀態。
   接上實驗室電腦的後端時：
     1. 把下面的 API_BASE 改成 'https://api.hungyi-tw.net'
     2. public/_headers 的 CSP connect-src 已經預先放行該網域，不用改
     3. 重跑 python3 tools/build_pages.py（讓 HTML 引用的雜湊版本號更新）
   後端要回傳什麼格式寫在 docs/DASHBOARD.md。
   ========================================================================== */
(function () {
  'use strict';

  // null = 靜態模式。接上後端後改成後端網址，例如 'https://api.hungyi-tw.net'
  var API_BASE = null;
  var TIMEOUT_MS = 4000;
  var MAX_ROWS = 20;

  var root = document.documentElement;
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }
  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function lang() { return root.getAttribute('data-lang') === 'en' ? 'en' : 'zh'; }
  function bi(zh, en) {
    return '<span class="i18n-zh">' + zh + '</span><span class="i18n-en">' + en + '</span>';
  }

  /* ---------- 語言 ---------- */
  function applyLang(l) {
    root.setAttribute('data-lang', l);
    root.setAttribute('lang', l === 'en' ? 'en' : 'zh-Hant-TW');
    var title = root.getAttribute('data-title-' + l);
    if (title) document.title = title;
    each('[data-lang-toggle]', function (b) {
      b.textContent = l === 'zh' ? 'EN' : '中文';
      b.setAttribute('aria-label', l === 'zh' ? 'Switch to English' : '切換為中文');
    });
    tick();
  }
  each('[data-lang-toggle]', function (b) {
    b.addEventListener('click', function () {
      var next = lang() === 'zh' ? 'en' : 'zh';
      applyLang(next); store('lang', next);
    });
  });

  /* ---------- 主題 ---------- */
  function theme() {
    var t = root.getAttribute('data-theme');
    if (t) return t;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  function syncTheme() {
    each('[data-theme-toggle]', function (b) {
      b.innerHTML = theme() === 'dark' ? bi('淺色', 'Light') : bi('深色', 'Dark');
    });
  }
  each('[data-theme-toggle]', function (b) {
    b.addEventListener('click', function () {
      var next = theme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next); store('theme', next); syncTheme();
    });
  });

  /* ---------- 時鐘 ---------- */
  var clock = document.querySelector('[data-dash-clock]');
  var WEEK = { zh: ['日', '一', '二', '三', '四', '五', '六'],
               en: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'] };
  function pad(n) { return n < 10 ? '0' + n : String(n); }
  function tick() {
    if (!clock) return;
    var d = new Date();
    var date = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
    var wd = lang() === 'zh' ? '週' + WEEK.zh[d.getDay()] : WEEK.en[d.getDay()];
    clock.textContent = date + ' ' + wd + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes());
    clock.setAttribute('datetime', d.toISOString());
  }

  applyLang(lang());
  syncTheme();
  setInterval(tick, 30000);

  /* ---------- 數字鍵 1–9 開啟對應連結 ---------- */
  var links = document.querySelectorAll('[data-dash-link]');
  document.addEventListener('keydown', function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey || e.isComposing) return;
    var tag = (e.target && e.target.tagName) || '';
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag) || (e.target && e.target.isContentEditable)) return;
    if (!/^[1-9]$/.test(e.key)) return;
    var a = links[Number(e.key) - 1];
    if (!a) return;
    e.preventDefault();
    if (a.target === '_blank') window.open(a.href, '_blank', 'noopener');
    else window.location.href = a.href;
  });

  /* ---------- 狀態膠囊 ---------- */
  var statusDot  = document.querySelector('[data-dash-dot]');
  var statusText = document.querySelector('[data-dash-text]');
  function setStatus(state, zh, en) {
    if (statusDot) statusDot.setAttribute('data-state', state);
    if (statusText) statusText.innerHTML = bi(zh, en);
  }

  if (!API_BASE) {
    setStatus('static', '靜態模式', 'Static mode');
    return;
  }

  /* ---------- 後端資料 ---------- */
  function fetchJSON(path) {
    var ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, TIMEOUT_MS);
    return fetch(API_BASE.replace(/\/$/, '') + path, {
      signal: ctrl ? ctrl.signal : undefined,
      credentials: 'omit',
      cache: 'no-store'
    }).then(function (r) {
      clearTimeout(timer);
      if (!r.ok) throw new Error(path + ' → HTTP ' + r.status);
      return r.json();
    });
  }

  /* 後端回傳的資料是外部輸入，一律用 textContent 插入，不要改成 innerHTML。 */
  function el(tag, cls, value) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (value != null && value !== '') n.textContent = String(value);
    return n;
  }

  var SHAPES = {
    projects: {
      title: function (i) { return i.title || '(未命名)'; },
      meta:  function (i) { return [i.status, i.owner, i.note].filter(Boolean).join(' · '); },
      aside: function (i) { return i.due || i.updated || ''; }
    },
    deadlines: {
      title: function (i) { return i.title || '(未命名)'; },
      meta:  function (i) { return [i.kind, i.note].filter(Boolean).join(' · '); },
      aside: function (i) { return i.date || ''; }
    },
    services: {
      dot:   function (i) { return i.up === false ? 'down' : 'up'; },
      title: function (i) { return i.name || '(未命名)'; },
      meta:  function (i) { return [i.up === false ? '離線' : '正常', i.detail].filter(Boolean).join(' · '); },
      aside: function (i) { return i.checked || ''; }
    }
  };

  function render(key, items) {
    var slot  = document.querySelector('[data-dash-slot="' + key + '"]');
    var panel = document.querySelector('[data-dash-panel="' + key + '"]');
    var count = document.querySelector('[data-dash-count="' + key + '"]');
    if (!slot) return;
    var shape = SHAPES[key];
    slot.textContent = '';
    items.slice(0, MAX_ROWS).forEach(function (item) {
      var li = el('li', 'd-row');
      if (shape.dot) {
        var dot = el('span', 'd-dot');
        dot.setAttribute('data-state', shape.dot(item));
        dot.setAttribute('aria-hidden', 'true');
        li.appendChild(dot);
      }
      var main = el('div', 'd-row__main');
      main.appendChild(el('p', 'd-row__title', shape.title(item)));
      var meta = shape.meta(item);
      if (meta) main.appendChild(el('p', 'd-row__meta', meta));
      li.appendChild(main);
      var aside = shape.aside(item);
      if (aside) li.appendChild(el('span', 'd-row__aside mono', aside));
      slot.appendChild(li);
    });
    if (count) count.textContent = items.length ? String(items.length) : '';
    if (panel) {
      if (items.length) panel.setAttribute('data-filled', '');
      else panel.removeAttribute('data-filled');
    }
  }

  setStatus('static', '連線中…', 'Connecting…');

  fetchJSON('/dashboard').then(function (data) {
    Object.keys(SHAPES).forEach(function (key) {
      if (Array.isArray(data[key])) render(key, data[key]);
    });
    // setStatus 走 innerHTML，外部字串先跳脫
    var when = data.updated ? ' · ' + String(data.updated)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;') : '';
    setStatus('live', '已連線' + when, 'Live' + when);
  }).catch(function (err) {
    // 後端掛掉時不要讓頁面壞掉：連結磚是靜態的，照常可用。
    setStatus('error', '後端無回應', 'Backend unreachable');
    if (window.console) console.warn('[dashboard]', err && err.message);
  });
})();
