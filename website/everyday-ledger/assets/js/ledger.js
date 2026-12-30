/* Everyday Ledger. Everything works without this file except the extras it adds. */
(function () {
  'use strict';
  var KEY = 'a7', doc = document, root = doc.documentElement;
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function set(fn) { var s = load(); fn(s); save(s); return s; }
  function $(q, r) { return (r || doc).querySelector(q); }
  function $$(q, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(q)); }
  function el(t, c, x) { var e = doc.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function toast(t) { var o = $('.toast'); if (o) o.remove(); o = el('div', 'toast', t); o.setAttribute('role', 'status'); doc.body.appendChild(o); setTimeout(function () { o.remove(); }, 2600); }
  var calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var cleanup = [];

  /* ---- colour mode ---- */
  function dark() { return root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme:dark)').matches; }
  function themeBtn() { $$('[data-a7=theme]').forEach(function (b) { b.setAttribute('aria-pressed', dark()); }); }

  /* ---- clicks shared by every page ---- */
  function menu(open) { var m = $('#a7-menu'), b = $('[data-a7=menu]'); if (!m || !b) return; m.classList.toggle('open', open); b.setAttribute('aria-expanded', open); $('span', b).textContent = open ? 'Close' : 'Menu'; doc.body.style.overflow = open ? 'hidden' : ''; }
  doc.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-a7]'); if (!b || b.tagName !== 'BUTTON') return;
    var a = b.dataset.a7, d = $('#a7-search');
    if (a === 'search') d.showModal();
    if (a === 'close') d.close();
    if (a === 'menu') menu(b.getAttribute('aria-expanded') !== 'true');
    if (a === 'theme') { var t = dark() ? 'light' : 'dark'; root.dataset.theme = t; set(function (s) { s.theme = t; }); themeBtn(); }
    if (a === 'surprise') { var l = JSON.parse($('.a7-pool').textContent); menu(false); location.href = l[Math.floor(Math.random() * l.length)]; }
    if (a === 'print') window.print();
    if (a === 'copy') { (navigator.clipboard ? navigator.clipboard.writeText(b.dataset.url) : Promise.reject()).then(function () { toast('Link copied'); }, function () { toast(b.dataset.url); }); }
    if (a === 'share') navigator.share({ title: doc.title, url: location.href }).catch(function () {});
    if (a === 'save') {
      var on; set(function (s) { s.saved = s.saved || {}; on = !s.saved[b.dataset.id]; if (on) s.saved[b.dataset.id] = [b.dataset.title, b.dataset.url]; else delete s.saved[b.dataset.id]; });
      b.setAttribute('aria-pressed', on); b.textContent = on ? 'Saved' : 'Save for later'; toast(on ? 'Added to your reading list' : 'Removed from your reading list');
    }
  });
  doc.addEventListener('keydown', function (e) { if (e.key === 'Escape') menu(false); });

  /* ---- page parts ---- */
  var parts = {
    guess: function (r) {
      var i = $('input', r), o = $('output', r), w = r.parentNode, ans = $('.ans', w);
      function f() { o.textContent = '₹' + (+i.value) + ' crore'; } i.addEventListener('input', f); f();
      $('button', r).addEventListener('click', function () {
        var c = $('template', w).content.cloneNode(true), gap = Math.round((i.value - r.dataset.answer) * 10) / 10;
        $('.diff', c).textContent = Math.abs(gap) < 0.6 ? 'You had it.' : 'You were ₹' + Math.abs(gap) + ' crore too ' + (gap > 0 ? 'high.' : 'low.');
        ans.replaceChildren(c);
      });
    },
    tabs: function (r) {
      var t = $$('[role=tab]', r);
      function go(n, focus) { t.forEach(function (b, i) { var on = i === n; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; $('#' + b.getAttribute('aria-controls'), r).hidden = !on; }); if (focus) t[n].focus(); }
      t.forEach(function (b, i) { b.addEventListener('click', function () { go(i); }); b.addEventListener('keydown', function (e) { var k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (k) { e.preventDefault(); go((i + k + t.length) % t.length, true); } }); });
    },
    line: function (r) {
      var D = JSON.parse(r.dataset.rows), tip = el('div', 'tip'); tip.hidden = true;
      function draw() {
        var w = r.clientWidth, h = r.clientHeight, L = 4, R = w < 520 ? 62 : 90, T = 26, B = 34, small = w < 520;
        if (!w) return;
        var X = function (i) { return L + 24 + i * (w - L - R - 24) / (D.length - 1); }, Y = function (v) { return T + (40 - v) / 40 * (h - T - B); };
        var s = '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="Youth unemployment in Kerala fell from 36.3 to 29.9 per cent between 2017–18 and 2023–24, while India fell from 17.8 to 10.2.">';
        [0, 10, 20, 30, 40].forEach(function (v) { s += '<line x1="' + L + '" x2="' + (w - R) + '" y1="' + Y(v) + '" y2="' + Y(v) + '" stroke="var(--line)"/><text x="' + L + '" y="' + (Y(v) - 5) + '">' + v + (v === 40 ? '%' : '') + '</text>'; });
        D.forEach(function (d, i) { if (!small || i % 3 === 0) s += '<text x="' + X(i) + '" y="' + (h - 8) + '" text-anchor="middle">' + d[0] + '</text>'; });
        [[2, 'var(--g2)', 'India'], [1, 'var(--red)', 'Kerala']].forEach(function (c) {
          s += '<path d="M' + D.map(function (d, i) { return X(i) + ' ' + Y(d[c[0]]); }).join('L') + '" fill="none" stroke="' + c[1] + '" stroke-width="' + (c[0] === 1 ? 4 : 3) + '" stroke-linejoin="round"/>';
          var e = D.length - 1; s += '<circle cx="' + X(e) + '" cy="' + Y(D[e][c[0]]) + '" r="5.5" fill="' + c[1] + '"/><text class="v" x="' + (X(e) + 13) + '" y="' + (Y(D[e][c[0]]) - 2) + '">' + D[e][c[0]] + '%</text><text x="' + (X(e) + 13) + '" y="' + (Y(D[e][c[0]]) + 16) + '">' + c[2] + '</text>';
        });
        r.innerHTML = s + '<line class="x" y1="' + T + '" y2="' + (h - B) + '" stroke="var(--ink)" visibility="hidden"/></svg>'; r.appendChild(tip);
        r.onpointermove = function (e) { var x = e.clientX - r.getBoundingClientRect().left, i = 0; D.forEach(function (d, j) { if (Math.abs(X(j) - x) < Math.abs(X(i) - x)) i = j; }); var g = $('.x', r); g.setAttribute('x1', X(i)); g.setAttribute('x2', X(i)); g.setAttribute('visibility', 'visible'); tip.hidden = false; tip.textContent = D[i][0] + ': Kerala ' + D[i][1].toFixed(1) + '%, India ' + D[i][2].toFixed(1) + '%'; tip.style.top = '0'; tip.style.left = Math.max(0, Math.min(w - tip.offsetWidth, X(i) - tip.offsetWidth / 2)) + 'px'; };
        r.onpointerleave = function () { tip.hidden = true; $('.x', r).setAttribute('visibility', 'hidden'); };
      }
      var ro = new ResizeObserver(draw); ro.observe(r); cleanup.push(function () { ro.disconnect(); });
    },
    prefs: function (r) {
      var b = $$('button', r); function mark(v) { b.forEach(function (x) { x.setAttribute('aria-pressed', (x.dataset.size || '') === (v || '')); }); } mark(load().size);
      b.forEach(function (x) { x.addEventListener('click', function () { var v = x.dataset.size; set(function (s) { s.size = v; }); if (v) root.style.setProperty('--read', v); else root.style.removeProperty('--read'); mark(v); }); });
    },
    save: function (b) { var s = load().saved || {}; if (s[b.dataset.id]) { b.setAttribute('aria-pressed', true); b.textContent = 'Saved'; } },
    share: function (b) { if (navigator.share) b.hidden = false; },
    filter: function (r) {
      var q = $('input', r), it = $$('.lib>div', r), f = ''; var c = $('.cnt', r);
      function go() { var v = q.value.trim().toLowerCase(), n = 0; it.forEach(function (d) { var ok = (!f || d.dataset.f === f) && (!v || d.textContent.toLowerCase().indexOf(v) > -1); d.hidden = !ok; d.style.display = ok ? '' : 'none'; if (ok) n++; }); c.textContent = n === 1 ? '1 idea' : n ? n + ' ideas' : 'No idea matches that. Try a shorter word.'; }
      q.addEventListener('input', go); $$('button', r).forEach(function (b) { b.addEventListener('click', function () { f = b.dataset.f; $$('button', r).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); go(); }); }); go();
    },
    map: function (r) {
      var N = JSON.parse(r.dataset.nodes), by = {}, E = [], info = $('.mapinfo', r.parentNode); N.forEach(function (n) { by[n.k] = n; });
      N.forEach(function (n) { n.r.forEach(function (k) { if (by[k]) E.push([n, by[k]]); }); });
      var F = ['markets', 'money', 'commons', 'state', 'behaviour'], cur = null;
      function draw() {
        var w = r.clientWidth, h = r.clientHeight; if (!w) return;
        N.forEach(function (n, i) { var a = F.indexOf(n.f) / 5 * 6.283 - 1.2, j = (i % 6) * 1.047; n.x = w / 2 + Math.cos(a) * w * .31 + Math.cos(j) * 80; n.y = h / 2 + Math.sin(a) * h * .3 + Math.sin(j) * 70; n.w = n.t.length * 8.2 + 34; });
        for (var s = 0; s < 420; s++) {
          E.forEach(function (e) { var dx = e[1].x - e[0].x, dy = e[1].y - e[0].y, d = Math.hypot(dx, dy) || 1, f = (d - w * .15) * .004; e[0].x += dx / d * f * 4; e[0].y += dy / d * f * 4; e[1].x -= dx / d * f * 4; e[1].y -= dy / d * f * 4; });
          for (var i = 0; i < N.length; i++) for (var j = i + 1; j < N.length; j++) { var p = N[i], q = N[j], dx = (p.x + p.w / 2) - (q.x + q.w / 2), dy = p.y - q.y, dd = dx * dx / 4 + dy * dy + 60, rp = 2600 / dd * (1 - s / 420); p.x += dx * rp * .05; q.x -= dx * rp * .05; p.y += dy * rp * .05; q.y -= dy * rp * .05; var ox = (p.w + q.w) / 2 + 12 - Math.abs(dx), oy = 40 - Math.abs(dy); if (ox > 0 && oy > 0) { if (oy < ox) { var m = oy / 2 * (dy < 0 ? -1 : 1) * .6; p.y += m; q.y -= m; } else { m = ox / 2 * (dx < 0 ? -1 : 1) * .3; p.x += m; q.x -= m; } } }
          N.forEach(function (n) { n.x = Math.max(12, Math.min(w - n.w, n.x)); n.y = Math.max(20, Math.min(h - 20, n.y)); });
        }
        r.innerHTML = '<svg role="group" aria-label="Map of economic ideas">' + E.map(function (e, i) { return '<line data-i="' + i + '" x1="' + e[0].x + '" y1="' + e[0].y + '" x2="' + e[1].x + '" y2="' + e[1].y + '"/>'; }).join('') + N.map(function (n) { return '<g role="button" tabindex="0" class="f-' + n.f + '" data-k="' + n.k + '"><circle cx="' + n.x + '" cy="' + n.y + '" r="' + (n.big ? 11 : 8) + '"/><text x="' + (n.x + 16) + '" y="' + (n.y + 5) + '">' + n.t.replace(/&/g, '&amp;') + '</text></g>'; }).join('') + '</svg>';
        $$('g[role=button]', r).forEach(function (g) { g.addEventListener('click', function () { pick(g.dataset.k); }); g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(g.dataset.k); } }); });
        if (cur) pick(cur);
      }
      function pick(k) {
        cur = k; var n = by[k], near = {}; near[k] = 1;
        E.forEach(function (e, i) { var on = e[0] === n || e[1] === n; if (on) { near[e[0].k] = 1; near[e[1].k] = 1; } var l = $('line[data-i="' + i + '"]', r); l.classList.toggle('on', on); l.classList.toggle('dim', !on); });
        $$('g[role=button]', r).forEach(function (g) { g.classList.toggle('dim', !near[g.dataset.k]); g.setAttribute('aria-pressed', g.dataset.k === k); });
        var a = el('a', '', 'Read the article'); a.href = n.u; var p = el('p', '', n.d + ' '); p.appendChild(a); info.replaceChildren(el('b', '', n.t), p);
      }
      var ro = new ResizeObserver(draw); ro.observe(r); cleanup.push(function () { ro.disconnect(); });
    },
    paths: function (r) { var d = load().done || {}; $$('li[data-id]', r).forEach(function (l) { if (d[l.dataset.id]) { l.classList.add('done'); l.appendChild(el('span', 'vh', ' (read)')); } }); },
    lemons: function (r) {
      var V = [2, 3, 4, 5, 6], N = 'ABCDE', col = ['#0E4B3D', '#2F6E7E', '#E9AE2C', '#D9794A', '#B8301E'], left, ol = $('ol', r), say = $('.say', r), nx = $('[data-do=next]', r);
      ol.innerHTML = V.map(function (v, i) { return '<li><svg viewBox="0 0 120 62" aria-hidden="true"><path fill="' + col[i] + '" d="M6 46V34Q7 29 16 28L28 26L42 12Q45 9 52 9H82Q88 9 92 13L104 26L112 28Q116 30 116 36V46Z"/><path fill="var(--paper)" d="M36 26L46 15H60V26ZM64 15H82L92 26H64Z"/><circle cx="31" cy="46" r="10"/><circle cx="91" cy="46" r="10"/><g fill="currentColor"><circle cx="31" cy="46" r="10"/><circle cx="91" cy="46" r="10"/></g></svg><b>Car ' + N[i] + '</b><span>Worth ₹' + v + ' lakh to its owner</span></li>'; }).join('');
      function reset() { left = V.slice(); $$('li', ol).forEach(function (l) { l.classList.remove('gone'); }); nx.disabled = false; say.textContent = 'Every car looks the same from outside. Buyers would happily pay a fifth more than each car is worth to its owner, so all five could be sold and everyone could gain.'; }
      nx.addEventListener('click', function () {
        var avg = left.reduce(function (a, b) { return a + b; }, 0) / left.length, offer = Math.round(avg * 1.2 * 10) / 10, stay = left.filter(function (v) { return v <= offer; }), gone = left.filter(function (v) { return v > offer; });
        gone.forEach(function (v) { ol.children[V.indexOf(v)].classList.add('gone'); });
        var names = gone.map(function (v) { return N[V.indexOf(v)]; });
        if (gone.length) say.textContent = 'The average car here is worth ₹' + avg + ' lakh, so buyers offer ₹' + offer + ' lakh. ' + (names.length > 1 ? 'The owners of ' + names.join(' and ') + ' keep their cars.' : 'The owner of ' + names[0] + ' keeps the car.') + ' The best has just left the market.';
        else { say.textContent = 'Buyers now offer ₹' + offer + ' lakh, and only the ' + (stay.length > 1 ? stay.length + ' weakest cars are' : 'weakest car is') + ' left for sale. Nobody lied. The good cars went home because nobody could prove they were good.'; nx.disabled = true; }
        left = stay;
      });
      $('[data-do=reset]', r).addEventListener('click', reset); reset();
    },
    inflate: function (r) {
      var a = $('#inf-r', r), y = $('#inf-y', r), o = $('output', r), s = $('.say', r);
      function f() { var v = Math.round(2000 / Math.pow(1 + a.value / 100, y.value - 2026)); o.textContent = '₹' + v.toLocaleString('en-IN'); s.textContent = 'is what a fixed ₹2,000 would buy in ' + y.value + ', in 2026 rupees.'; $('b', $('label[for=inf-r]', r)).textContent = (+a.value) + '%'; $('b', $('label[for=inf-y]', r)).textContent = y.value; }
      a.addEventListener('input', f); y.addEventListener('input', f); f();
    },
    savedlist: function (r) { list(r, load().saved, 'saved'); },
    contlist: function (r) { list(r, load().cont, 'cont'); }
  };
  function list(r, o, k) {
    var ids = Object.keys(o || {}); if (!ids.length) return; var ul = el('ul');
    ids.reverse().forEach(function (id) { var li = el('li'), a = el('a', '', o[id][0]), b = el('button', '', 'Remove'); a.href = o[id][1]; b.type = 'button'; b.setAttribute('aria-label', 'Remove ' + o[id][0]); b.addEventListener('click', function () { set(function (s) { delete s[k][id]; }); li.remove(); }); li.appendChild(a); if (o[id][2]) li.appendChild(el('small', '', o[id][2] + '% read')); li.appendChild(b); ul.appendChild(li); });
    r.replaceChildren(ul);
  }

  /* ---- article: progress, section highlight, continue reading ---- */
  function article(r) {
    var read = $('.abody .read', r), sv = $('[data-a7=save]', r); if (!read || !sv) return;
    var bar = el('div', 'prog'); bar.setAttribute('aria-hidden', 'true'); doc.body.appendChild(bar);
    var links = $$('.toc a', r), heads = links.map(function (a) { return doc.getElementById(decodeURIComponent(a.dataset.to || a.hash.slice(1))); }), last = 0, tick = false;
    var toc = $('.toc', r); if (toc && innerWidth < 900) toc.open = false;
    function f() {
      tick = false; var b = read.getBoundingClientRect(), p = Math.max(0, Math.min(1, (innerHeight * .6 - b.top) / b.height)); bar.style.transform = 'scaleX(' + p + ')';
      var n = -1; heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < 140) n = i; }); links.forEach(function (a, i) { if (i === n) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
      var pc = Math.round(p * 100); if (Math.abs(pc - last) >= 5) { last = pc; set(function (s) { s.cont = s.cont || {}; s.done = s.done || {}; if (pc > 92) { s.done[sv.dataset.id] = 1; delete s.cont[sv.dataset.id]; } else if (pc > 8) s.cont[sv.dataset.id] = [sv.dataset.title, sv.dataset.url, pc]; }); }
    }
    function on() { if (!tick) { tick = true; requestAnimationFrame(f); } }
    addEventListener('scroll', on, { passive: true }); cleanup.push(function () { removeEventListener('scroll', on); bar.remove(); });
  }

  function init(r) { cleanup.splice(0).forEach(function (f) { f(); }); menu(false); themeBtn(); $$('[data-a7]', r).forEach(function (n) { if (parts[n.dataset.a7]) parts[n.dataset.a7](n); }); article(r); }
  window.A7 = { init: init, toast: toast };
  if (!window.A7_MANUAL) init(doc);
})();
