/* hungyi-tw.net — /dashboard 的資料層
   ==========================================================================
   目前是靜態模式：連結啟動器直接寫在 HTML 裡，沒有這個檔案也完整可用。

   之後要接上實驗室電腦的後端時，只要把下面的 API_BASE 改成實際網址即可，
   HTML 一行都不用動。後端要回傳什麼格式寫在 docs/DASHBOARD.md。

   接上後端的三個步驟：
     1. 這裡的 API_BASE 改成 'https://api.hungyi-tw.net'
     2. public/_headers 的 CSP connect-src 已經預先放行該網域，不用改
     3. 重跑 python3 tools/build_pages.py（讓 HTML 引用的雜湊版本號更新）
   ========================================================================== */
(function () {
  'use strict';

  // null = 靜態模式。接上後端後改成後端網址，例如 'https://api.hungyi-tw.net'
  var API_BASE = null;

  var TIMEOUT_MS = 4000;

  var statusDot  = document.querySelector('[data-dash-dot]');
  var statusText = document.querySelector('[data-dash-text]');

  function setStatus(state, zh, en) {
    if (statusDot) statusDot.setAttribute('data-state', state);
    if (!statusText) return;
    statusText.innerHTML = '<span class="i18n-zh">' + zh + '</span>'
                         + '<span class="i18n-en">' + en + '</span>';
  }

  if (!API_BASE) {
    setStatus('static', '靜態模式 · 尚未接上後端', 'Static mode · backend not connected');
    return;
  }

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

  /* 後端回傳的資料是外部輸入，一律當文字插入，不要用 innerHTML 塞進來。 */
  function text(el, value) { el.textContent = value == null ? '' : String(value); }

  function el(tag, cls, value) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (value != null) text(n, value);
    return n;
  }

  function renderEntries(slot, items, shape) {
    slot.textContent = '';
    items.slice(0, 20).forEach(function (item) {
      var li = el('li', 'entry-list__item');
      li.appendChild(el('span', 'entry-list__when mono-sm', shape.when(item)));
      var box = document.createElement('div');
      box.appendChild(el('h3', 'entry-list__title h3', shape.title(item)));
      box.appendChild(el('p', 'entry-list__where caption', shape.where(item)));
      if (shape.desc(item)) box.appendChild(el('p', 'entry-list__desc body-sm', shape.desc(item)));
      li.appendChild(box);
      slot.appendChild(li);
    });
    var section = slot.closest('[hidden]');
    if (section && items.length) section.removeAttribute('hidden');
  }

  var SHAPES = {
    projects: {
      when:  function (i) { return i.due || i.updated || ''; },
      title: function (i) { return i.title || '(未命名)'; },
      where: function (i) { return [i.status, i.owner].filter(Boolean).join(' · '); },
      desc:  function (i) { return i.note || ''; }
    },
    deadlines: {
      when:  function (i) { return i.date || ''; },
      title: function (i) { return i.title || '(未命名)'; },
      where: function (i) { return i.kind || ''; },
      desc:  function (i) { return i.note || ''; }
    },
    services: {
      when:  function (i) { return i.checked || ''; },
      title: function (i) { return i.name || '(未命名)'; },
      where: function (i) { return i.up === false ? '離線' : '正常'; },
      desc:  function (i) { return i.detail || ''; }
    }
  };

  fetchJSON('/dashboard').then(function (data) {
    Object.keys(SHAPES).forEach(function (key) {
      var slot = document.querySelector('[data-dash-slot="' + key + '"]');
      if (slot && Array.isArray(data[key])) renderEntries(slot, data[key], SHAPES[key]);
    });
    var when = data.updated ? String(data.updated) : '';
    setStatus('live', '已連線' + (when ? ' · ' + when : ''),
                      'Live' + (when ? ' · ' + when : ''));
  }).catch(function (err) {
    // 後端掛掉時不要讓頁面壞掉：連結啟動器是靜態的，照常可用。
    setStatus('error', '後端無回應，顯示靜態內容', 'Backend unreachable, showing static content');
    if (window.console) console.warn('[dashboard]', err && err.message);
  });
})();
