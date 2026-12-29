/* 문 앞의 1위 — valve.js
   1) 첫 화면 밸브: 드래그(반시계 270°) · 1탭 · 키보드 · 소리 · 화면 밝아짐 → 결과로 스크롤
   2) 분야 칩: 서버 렌더와 같은 마크업을 즉시 다시 그려 끼움(history.pushState)
   3) 체크리스트 저장 / 재방문 노트 (localStorage)                                     */
(function () {
  'use strict';
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  /* ------------------------------------------------ 데이터 (SSR이 심어 둔 JSON) */
  var payload = null;
  try { payload = JSON.parse($('#field-data').textContent); } catch (e) { payload = null; }
  var FIELDS = payload && payload.fields ? payload.fields : {};

  /* ------------------------------------------------ 1) 밸브 */
  var scene = $('#scene');
  var wheel = $('#valveWheel');
  var isHomeScene = scene && scene.getAttribute('data-mode') === 'home';

  var angle = 0, locked = false, dragging = false, lastAngle = null, raf = null;
  var audioCtx = null, dripTimer = null, soundOn = store('df_sound') !== '0';

  function angleAt(ev) {
    var r = wheel.getBoundingClientRect();
    var cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    return Math.atan2(ev.clientY - cy, ev.clientX - cx) * 180 / Math.PI;
  }
  function setAngle(a) {
    angle = Math.max(-270, Math.min(0, a));
    wheel.setAttribute('transform', 'rotate(' + angle.toFixed(1) + ' 160 160)');
    var p = -angle / 270;
    var pct = Math.round(p * 100);
    var pctEl = $('#valvePct'), stEl = $('#valveState'), sub = $('#sceneSub'), h1 = $('#sceneH1');
    if (pctEl) pctEl.textContent = pct + '%';
    if (stEl) stEl.textContent = p >= 1 ? '잠김' : (p >= 0.85 ? '거의 잠겼다' : (p >= 0.45 ? '절반쯤 잠김' : (p > 0 ? '조금씩 잠기는 중' : '새고 있음')));
    wheel.setAttribute('aria-valuenow', String(pct));
    wheel.setAttribute('aria-valuetext', pct + '% 잠김');
    scene.style.setProperty('--flow', String(Math.max(0, 1 - p * 1.1)));
    if (sub && h1 && p >= 1 && !locked) { /* 잠금 순간 핸들러에서 문구 교체 */ }
  }
  function initAudio() {
    if (audioCtx) return;
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try { audioCtx = new AC(); } catch (e) { audioCtx = null; }
  }
  function playDrip() {
    if (!soundOn || !audioCtx || audioCtx.state === 'suspended') return;
    try {
      var t = audioCtx.currentTime, o = audioCtx.createOscillator(), g = audioCtx.createGain();
      o.type = 'sine'; o.frequency.setValueAtTime(1150, t); o.frequency.exponentialRampToValueAtTime(560, t + 0.075);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.05, t + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
      o.connect(g); g.connect(audioCtx.destination); o.start(t); o.stop(t + 0.1);
    } catch (e) {}
  }
  function playStop() {
    if (!soundOn || !audioCtx) return;
    try {
      var t = audioCtx.currentTime, o = audioCtx.createOscillator(), g = audioCtx.createGain();
      o.type = 'sawtooth'; o.frequency.setValueAtTime(240, t); o.frequency.exponentialRampToValueAtTime(68, t + 0.34);
      g.gain.setValueAtTime(0.07, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.38);
      o.connect(g); g.connect(audioCtx.destination); o.start(t); o.stop(t + 0.4);
      var o2 = audioCtx.createOscillator(), g2 = audioCtx.createGain();
      o2.type = 'square'; o2.frequency.setValueAtTime(760, t + 0.05);
      g2.gain.setValueAtTime(0.03, t + 0.05); g2.gain.exponentialRampToValueAtTime(0.0001, t + 0.11);
      o2.connect(g2); g2.connect(audioCtx.destination); o2.start(t + 0.05); o2.stop(t + 0.12);
    } catch (e) {}
  }
  function startDripLoop() {
    stopDripLoop();
    if (!soundOn) return;
    dripTimer = window.setInterval(function () { if (!locked && !document.hidden) playDrip(); }, 820);
  }
  function stopDripLoop() { if (dripTimer) { window.clearInterval(dripTimer); dripTimer = null; } }

  function askUnlock() {
    if (locked) return;
    if (reduceMotion) { lockNow(null); return; }
    if (raf) cancelAnimationFrame(raf);
    var start = angle, t0 = performance.now(), dur = 820;
    (function step(now) {
      var k = Math.min(1, (now - t0) / dur);
      var e = 1 - Math.pow(1 - k, 3);
      setAngle(start + (-270 - start) * e);
      if (k < 1) raf = requestAnimationFrame(step); else { raf = null; lockNow(null); }
    })(t0);
  }
  function lockNow(ev) {
    if (locked) return;
    locked = true; dragging = false;
    if (raf) { cancelAnimationFrame(raf); raf = null; }
    setAngle(-270);
    scene.classList.add('is-shut');
    var h1 = $('#sceneH1'), sub = $('#sceneSub'), tap = $('#valveTap'), skip = $('#skipValve');
    if (h1) h1.textContent = '물이 멈췄다.';
    if (sub) sub.textContent = '이제, AI가 1위로 부른 곳을 연다.';
    if (tap) tap.disabled = true;
    if (skip) skip.textContent = '결과로 내려가기 ↓';
    stopDripLoop(); playStop();
    document.documentElement.classList.remove('js-locked');
    if (ev && ev.preventDefault) ev.preventDefault();
    var target = $('#result');
    window.setTimeout(function () {
      if (target) target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
    }, reduceMotion ? 0 : 680);
  }

  if (isHomeScene && wheel) {
    wheel.addEventListener('pointerdown', function (ev) {
      if (locked) return;
      initAudio(); if (audioCtx && audioCtx.state === 'suspended') { try { audioCtx.resume(); } catch (e) {} }
      startDripLoop();
      dragging = true; lastAngle = angleAt(ev);
      scene.classList.add('is-dragging');
      try { wheel.setPointerCapture(ev.pointerId); } catch (e) {}
      ev.preventDefault();
    });
    wheel.addEventListener('pointermove', function (ev) {
      if (!dragging || locked) return;
      var a = angleAt(ev), d = a - lastAngle;
      if (d > 180) d -= 360; if (d < -180) d += 360;
      lastAngle = a;
      if (d < 0) { setAngle(angle + d); if (angle <= -270) lockNow(null); }
    });
    function endDrag() { if (!dragging) return; dragging = false; scene.classList.remove('is-dragging'); }
    wheel.addEventListener('pointerup', endDrag);
    wheel.addEventListener('pointercancel', endDrag);
    wheel.addEventListener('lostpointercapture', endDrag);
    wheel.addEventListener('keydown', function (ev) {
      if (locked) return;
      if (ev.key === 'ArrowLeft' || ev.key === 'ArrowDown') { setAngle(angle - 18); ev.preventDefault(); if (angle <= -270) lockNow(null); }
      else if (ev.key === 'ArrowRight' || ev.key === 'ArrowUp') { setAngle(angle + 18); ev.preventDefault(); }
      else if (ev.key === 'Enter' || ev.key === ' ') { askUnlock(); ev.preventDefault(); }
      else if (ev.key === 'End') { askUnlock(); ev.preventDefault(); }
    });
    var tapBtn = $('#valveTap');
    if (tapBtn) tapBtn.addEventListener('click', function () { initAudio(); askUnlock(); });
    var skipLink = $('#skipValve');
    if (skipLink) skipLink.addEventListener('click', function (ev) { lockNow(ev); });
    var sndBtn = $('#soundToggle');
    if (sndBtn) {
      sndBtn.setAttribute('aria-pressed', soundOn ? 'true' : 'false');
      sndBtn.textContent = soundOn ? '켜짐' : '꺼짐';
      sndBtn.addEventListener('click', function () {
        soundOn = !soundOn; store('df_sound', soundOn ? '1' : '0');
        sndBtn.setAttribute('aria-pressed', soundOn ? 'true' : 'false');
        sndBtn.textContent = soundOn ? '켜짐' : '꺼짐';
        if (soundOn) { initAudio(); startDripLoop(); } else stopDripLoop();
      });
    }
    setAngle(0);
  }

  /* ------------------------------------------------ 2) 분야 패널 렌더 (SSR과 같은 마크로) */
  function emptyPanelHTML(f) {
    return '<section class="panel" id="fieldPanel" data-field="' + esc(f.id) + '" aria-live="polite">' +
      '<header class="panel-head"><p class="eyebrow"><span class="dot" aria-hidden="true"></span>측정 주 ' + esc(f.week) + ' · 출처 GenRank.com</p>' +
      '<h2 class="panel-h2">지금 찾는 것 — <span class="cat-name">' + esc(f.name_ko) + '</span></h2></header>' +
      '<div class="card empty-card"><h3>이번 주 순위가 비어 있습니다</h3><p>' + esc(f.name_ko) + '의 이번 주 순위를 GenRank.com API가 주지 않았습니다.</p>' +
      '<p class="src-line">출처: <a href="' + esc(f.category_url) + '" target="_blank" rel="noopener">GenRank.com · ' + esc(f.name_ko) + ' 순위 ↗</a> · ' + esc(f.week) + ' · 빈 결과 안내</p></div></section>';
  }
  function panelHTML(f) {
    if (f.empty) return emptyPanelHTML(f);
    var rows = f.rows.map(function (r) {
      return '<li class="rank-row cls-' + esc(r.tone) + '">' +
        '<span class="rank-no">' + r.rank + '</span>' +
        '<div class="rank-body">' +
          '<div class="rank-top"><a class="rank-name" href="' + esc(r.href) + '" target="_blank" rel="noopener">' + esc(r.name) + ' <span class="ext" aria-hidden="true">↗</span></a>' +
          '<span class="badge b-' + esc(r.tone) + '">' + esc(r.badge) + '</span></div>' +
          '<div class="rank-meta"><span class="rank-score">' + esc(r.score) + '</span><span class="rank-delta ' + esc(r.dcls) + '">' + esc(r.delta) + '</span></div>' +
          '<div class="rank-bar" aria-hidden="true"><i style="width:' + r.w + '%"></i></div>' +
        '</div></li>';
    }).join('');
    var askRows = f.ask.rows.map(function (a) {
      return '<div class="ask-row ' + esc(a.cls) + '"><span class="ask-name">' + esc(a.name) + '</span>' +
        '<span class="ask-meter" aria-hidden="true"><i style="width:' + a.pct + '%"></i></span>' +
        '<span class="ask-num"><b>' + a.ask + '</b> / ' + a.n + '</span></div>';
    }).join('');
    var quotes = f.ask.quotes.map(function (q) {
      return '<blockquote class="quote"><p>“' + esc(q.text) + '”</p><footer><b>' + esc(q.model) + '</b> 답변 원문 · 질문 “' + esc(q.qtext) + '” · ' +
        '<a href="/q/' + esc(q.qslug) + '">질문 페이지</a> · <a href="' + esc(q.qurl) + '" target="_blank" rel="noopener">GenRank 원문 ↗</a></footer></blockquote>';
    }).join('');
    var m = f.matrix;
    var ths = m.surfaces.map(function (s) { return '<th>' + esc(s) + '</th>'; }).join('');
    var mrows = m.rows.map(function (r) {
      var cells = r.cells.map(function (c) { return '<td>' + c + '</td>'; }).join('');
      return '<tr class="' + (r.lead ? 'is-lead' : '') + '"><th scope="row">' + r.rank + '</th>' +
        '<td class="mname">' + esc(r.name) + ' <span class="badge b-' + esc(r.tone) + '">' + esc(r.badge) + '</span></td>' +
        cells + '<td class="mtot"><b>' + r.total + '</b></td></tr>';
    }).join('');

    return '<section class="panel" id="fieldPanel" data-field="' + esc(f.id) + '" aria-live="polite">' +
      '<header class="panel-head">' +
        '<p class="eyebrow"><span class="dot" aria-hidden="true"></span>방금 잠근 밸브 아래 · 측정 주 ' + esc(f.week) + ' · 출처 GenRank.com</p>' +
        '<h2 class="panel-h2">지금 찾는 것 — <span class="cat-name">' + esc(f.name_ko) + '</span></h2>' +
        '<p class="panel-lede">' + esc(f.hook) + '</p>' +
      '</header>' +
      '<ol class="rank-list" aria-label="' + esc(f.name_ko) + ' 상위 5위">' + rows + '</ol>' +
      '<p class="src-line">출처: <a href="' + esc(f.category_url) + '" target="_blank" rel="noopener">GenRank.com · ' + esc(f.name_ko) + ' 순위 ↗</a> · 측정 주 ' + esc(f.week) + ' · 방법론 <a href="https://www.genrank.com/methodology" target="_blank" rel="noopener">v' + esc(f.method_ver) + ' ↗</a> · 상위 10곳 중 5곳 표시</p>' +

      '<section class="card ask-card" aria-labelledby="askH">' +
        '<h3 class="h3" id="askH"><span class="tag">발견</span>AI는 기사를 부르기 전에 <em>동네</em>를 묻는다</h3>' +
        '<p class="card-lede">' + f.ask.head + '</p>' +
        '<div class="ask-list">' + askRows + '</div>' +
        '<p class="ask-legend">가로막대 = 그 AI 서비스 답변 중 <b>이름 0개 &amp; 지역 되묻기</b> 비율 · 기준 ' + esc(f.week) + '</p>' +
        quotes +
        '<p class="mini">이 분야 답변에서 가장 많이 불린 이름: <b>' + esc(f.ask.named) + '</b></p>' +
        '<p class="src-line">출처: <a href="' + esc(f.category_url) + '" target="_blank" rel="noopener">GenRank.com · ' + esc(f.name_ko) + '</a> · ' + esc(f.week) + ' · 활성 질문 ' + f.ask.qa + '개 × 6개 AI 서비스 응답 ' + f.ask.resp + '개 · 지역 되묻기 문장 자동 판정</p>' +
      '</section>' +

      '<section class="card matrix-card" aria-labelledby="mxH">' +
        '<h3 class="h3" id="mxH"><span class="tag">4주 득표</span>답변 ' + m.trials + '편 중 ' + esc(m.lead_name) + ' ' + m.lead_mentions + '편 (' + m.lead_pct + '%)</h3>' +
        '<div class="tablewrap" tabindex="0" role="region" aria-label="AI 서비스별 언급 표"><table class="matrix">' +
        '<thead><tr><th>#</th><th>이름</th>' + ths + '<th>합계</th></tr></thead><tbody>' + mrows + '</tbody></table></div>' +
        '<p class="src-line">출처: <a href="' + esc(f.category_url) + '" target="_blank" rel="noopener">GenRank.com · ' + esc(f.name_ko) + ' AI 서비스별 언급</a> · 4주 집계 ' + esc(m.window_from) + ' ~ ' + esc(m.window_to) + ' · 셀 = 그 AI 서비스의 답변 ' + m.trials + '개 중 언급한 답변 수</p>' +
      '</section>' +

      '<div class="actions" aria-label="바로 할 일">' +
        '<a class="act act-primary" href="' + esc(f.act1.href) + '" target="_blank" rel="noopener"><span class="act-k">' + esc(f.act1.k) + '</span><span class="act-v">' + esc(f.act1.v) + '</span></a>' +
        '<a class="act" href="/ics/75.ics" download="doorfront-first-genrank-0103.ics"><span class="act-k">01-03 7.5 재판 알림</span><span class="act-v">.ics 받기 ↓</span></a>' +
        '<a class="act" href="/checklist" id="checklistBtn" data-save><span class="act-k">배관·에어컨 체크리스트</span><span class="act-v" id="checklistState">저장하기 →</span></a>' +
      '</div>' +
    '</section>';
  }

  function setMetaTitle(f) {
    document.title = f.title;
    var d = document.querySelector('meta[name="description"]'); if (d) d.setAttribute('content', f.desc);
    var ot = document.querySelector('meta[property="og:title"]'); if (ot) ot.setAttribute('content', f.title);
    var od = document.querySelector('meta[property="og:description"]'); if (od) od.setAttribute('content', f.desc);
    var base = document.body.getAttribute('data-base') || '';
    var path = '/field/' + f.id;
    var can = document.querySelector('link[rel="canonical"]'); if (can) can.setAttribute('href', base + path);
    var ou = document.querySelector('meta[property="og:url"]'); if (ou) ou.setAttribute('content', base + path);
    var ogi = document.querySelector('meta[property="og:image"]'); if (ogi) ogi.setAttribute('content', base + '/og/field-' + f.id + '.png');
    var twi = document.querySelector('meta[name="twitter:image"]'); if (twi) twi.setAttribute('content', base + '/og/field-' + f.id + '.png');
    var twt = document.querySelector('meta[name="twitter:title"]'); if (twt) twt.setAttribute('content', f.title);
  }

  function applySavedState() {
    var btn = $('#checklistBtn'), st = $('#checklistState');
    if (!btn || !st) return;
    if (store('df_checklist_saved') === '1') { btn.classList.add('is-saved'); st.textContent = '저장됨 ✓ 다시 열기'; }
  }

  function selectField(id, opts) {
    opts = opts || {};
    var f = FIELDS[id];
    if (!f) return;
    var panel = $('#fieldPanel');
    if (panel) panel.outerHTML = panelHTML(f);
    $$('#chips .chip').forEach(function (c) {
      var on = c.getAttribute('data-field') === id;
      c.classList.toggle('is-on', on);
      if (on) c.setAttribute('aria-current', 'true'); else c.removeAttribute('aria-current');
    });
    // 장면 문구 (분야 페이지의 잠긴 밸브 배너)
    if (scene && !isHomeScene) {
      var k = $('#sceneKicker'), h = $('#sceneH1'), s = $('#sceneSub');
      if (k) k.textContent = '밤 10시 반 · ' + f.moment;
      if (h) h.textContent = f.label;
      if (s) s.textContent = '밸브는 잠겼다 — 지금 찾는 것은 ' + f.name_ko;
    }
    document.body.setAttribute('data-field', id);
    if (opts.push !== undefined || opts.replace !== undefined) {
      var url = '/field/' + id;
      try {
        if (opts.push) history.pushState({ field: id }, '', url);
        else if (opts.replace) history.replaceState({ field: id }, '', url);
      } catch (e) {}
      if (opts.replace || opts.push) setMetaTitle(f);
    }
    applySavedState();
  }

  var chips = $('#chips');
  if (chips && Object.keys(FIELDS).length) {
    chips.addEventListener('click', function (ev) {
      var a = ev.target.closest ? ev.target.closest('.chip') : null;
      if (!a) return;
      var id = a.getAttribute('data-field');
      if (!id || !FIELDS[id]) return;
      ev.preventDefault();
      var wasField = /^\/field\//.test(location.pathname);
      selectField(id, { push: true, replace: wasField && false });
      try { localStorage.setItem('df_saved_field', id); saveFieldSnapshot(id); } catch (e) {}
    });
    window.addEventListener('popstate', function () {
      var m = location.pathname.match(/^\/field\/([\w-]+)/);
      if (m && FIELDS[m[1]]) selectField(m[1], {});
      else if (FIELDS[document.body.getAttribute('data-field')]) selectField(document.body.getAttribute('data-field'), {});
    });
  }

  function saveFieldSnapshot(id) {
    var f = FIELDS[id]; if (!f) return;
    try { localStorage.setItem('df_saved', JSON.stringify({ field: id, week: f.week, first: f.rows[0].name, cls: f.rows[0].tone, badge: f.rows[0].badge })); } catch (e) {}
  }

  // 체크리스트 저장 버튼 (패널이 다시 그려져도 동작하도록 위임)
  document.addEventListener('click', function (ev) {
    var btn = ev.target.closest ? ev.target.closest('#checklistBtn') : null;
    if (!btn) return;
    var st = $('#checklistState');
    if (store('df_checklist_saved') === '1') {
      try {
        var checks = JSON.parse(store('df_checks') || '{}');
        if (!checks.valve) { checks.valve = true; store('df_checks', JSON.stringify(checks)); }
      } catch (e) {}
      return; // /checklist 로 이동
    }
    ev.preventDefault();
    store('df_checklist_saved', '1');
    try {
      var c = JSON.parse(store('df_checks') || '{}');
      c.valve = true; store('df_checks', JSON.stringify(c));
    } catch (e) {}
    if (st) st.textContent = '저장됨 ✓ 다시 열기';
    if (btn) btn.classList.add('is-saved');
    try { store('df_saved_field', (FIELDS[document.body.getAttribute('data-field')] || {}).id || 'plumbing'); } catch (e) {}
    saveFieldSnapshot(document.body.getAttribute('data-field'));
  });

  /* ------------------------------------------------ 3) 체크리스트 페이지 */
  var chkList = $('#checklist');
  if (chkList) {
    var boxes = $$('input[data-chk]', chkList);
    function readChecks() { try { return JSON.parse(store('df_checks') || '{}'); } catch (e) { return {}; } }
    function paintCount() {
      var n = boxes.filter(function (b) { return b.checked; }).length;
      var c = $('#chkCount'); if (c) c.textContent = String(n);
    }
    var saved = readChecks();
    boxes.forEach(function (b) { b.checked = !!saved[b.getAttribute('data-chk')]; });
    paintCount();
    chkList.addEventListener('change', function (ev) {
      var b = ev.target;
      if (!b || !b.getAttribute) return;
      var key = b.getAttribute('data-chk'); if (!key) return;
      var c = readChecks(); c[key] = b.checked;
      store('df_checks', JSON.stringify(c)); store('df_checklist_saved', '1');
      paintCount();
    });
    var reset = $('#chkReset');
    if (reset) reset.addEventListener('click', function () {
      boxes.forEach(function (b) { b.checked = false; });
      store('df_checks', '{}'); store('df_checklist_saved', '0'); paintCount();
    });
  }

  /* ------------------------------------------------ 4) 재방문: 저장한 분야 복원 + 노트 */
  (function revisit() {
    if (!Object.keys(FIELDS).length) return;
    var savedField = store('df_saved_field');
    var saved = null; try { saved = JSON.parse(store('df_saved') || 'null'); } catch (e) {}
    var cur = document.body.getAttribute('data-field');
    if (savedField && FIELDS[savedField] && scene && isHomeScene) {
      selectField(savedField, {});
      cur = savedField;
    }
    var f = FIELDS[cur]; if (!f || !scene) return;
    var sub = $('#sceneSub'); if (!sub) return;
    var note = document.createElement('p');
    note.className = 'revisit';
    note.id = 'revisitNote';
    if (saved && saved.field === cur && saved.week !== f.week) {
      var changed = saved.first !== f.rows[0].name;
      note.className = 'revisit changed';
      note.textContent = '지난번(' + saved.week + ') 저장한 ' + f.label + ': 1위 ' + saved.first + ' → 지금 ' + f.rows[0].name + (changed ? ' (바뀜!)' : ' (유지)');
    } else if (saved && saved.field === cur) {
      note.textContent = '저장한 분야 · ' + f.label + ' — 1위 ' + f.rows[0].name + '(' + f.rows[0].badge + ') · 다음 측정은 일요일';
    } else {
      return;
    }
    sub.insertAdjacentElement('afterend', note);
  })();
})();
