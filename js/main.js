/* L'Usine Canard : le seul script du site (classique, pas un module : il marche aussi
   ouvert depuis le disque). La grille de cases du fond, la scène du haut des pages,
   le menu et ses jeux, les apparitions, la visionneuse, les jeux à lancer dans la page
   et l'adresse à copier. */
(function () {
  'use strict';

  var root = document.documentElement;
  root.classList.add('js');

  // La langue de la page (les pages anglaises sont dans en/), et où est le site par rapport à elle.
  var EN = root.lang === 'en';
  function T(fr, en) { return EN ? en : fr; }
  var me = document.currentScript && document.currentScript.src;
  var BASE = me ? me.replace(/js\/main\.js(\?.*)?$/, '') : '';

  // Le mode « animations coupées » (réglages d'accessibilité, ou le système qui le demande).
  function still() { return root.classList.contains('a11y-still'); }

  function noop() {}
  function clamp01(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function rand(min, max) { return Math.random() * (max - min) + min; }

  // La taille des cases, partout la même : la largeur de la fenêtre / 30, 20 ou 10.
  function tileSize() {
    var vw = window.innerWidth;
    return vw / (vw > 1200 ? 30 : vw > 780 ? 20 : 10);
  }

  var LIT = 0.5;            // une case allumée : blanc à 50 %, comme avant
  var FADE = 400;           // ms pour s'éteindre
  var RADIUS = 4;           // rayon de l'onde d'un clic, en cases
  var RING_DELAY = 50;      // ms entre deux anneaux de l'onde
  var FLASH = 100;          // ms qu'une case de l'onde reste allumée

  function fadeAlpha(until, now, top) {
    if (now <= until) return top;
    var p = (now - until) / FADE;
    if (p >= 1) return 0;
    return top * Math.pow(1 - p, 1.8);   // un « ease-out », comme la transition CSS d'avant
  }

  /* ======================================================================
     Les sons des cases (ceux de l'ancien site)
     ====================================================================== */
  var AC = window.AudioContext || window.webkitAudioContext;
  var audio = null;
  var buffers = {};
  var playing = [];
  var MAX_SOUNDS = 3;
  var soundOn = true;
  try { soundOn = localStorage.getItem('uc-sound') !== 'off'; } catch (err) { /* pas de stockage */ }

  function load(name) {
    fetch(BASE + 'audio/' + name + '.wav')
      .then(function (r) { return r.arrayBuffer(); })
      .then(function (data) {
        audio.decodeAudioData(data, function (buf) { buffers[name] = buf; }, noop);
      })
      .catch(noop);   // ouvert depuis le disque : on se passe des sons
  }

  function unlock() {
    if (!AC) return;
    if (!audio) {
      audio = new AC();
      ['hover-tile', 'click-tile', 'click-tile-2'].forEach(load);
    }
    if (audio.state === 'suspended') audio.resume();
  }
  window.addEventListener('pointerdown', unlock, { passive: true });
  window.addEventListener('keydown', unlock);

  function play(name, volume, filterHz) {
    if (!soundOn || !audio || audio.state !== 'running' || !buffers[name]) return;
    if (playing.length >= MAX_SOUNDS) {
      var oldest = playing.shift();
      try { oldest.stop(); } catch (err) { /* déjà fini */ }
    }
    var src = audio.createBufferSource();
    src.buffer = buffers[name];
    var gain = audio.createGain();
    gain.gain.value = volume;
    src.connect(gain);
    if (filterHz) {
      var filter = audio.createBiquadFilter();
      filter.frequency.value = filterHz;
      gain.connect(filter);
      filter.connect(audio.destination);
    } else {
      gain.connect(audio.destination);
    }
    src.onended = function () {
      var k = playing.indexOf(src);
      if (k >= 0) playing.splice(k, 1);
    };
    playing.push(src);
    src.start();
  }

  function playHover() { play('hover-tile', rand(0.8, 1), rand(800, 1200)); }
  function playClick() { play(Math.random() < 0.5 ? 'click-tile' : 'click-tile-2', 0.5); }

  /* ======================================================================
     La grille de cases du fond (celle de l'ancien site, sur un canvas) :
     une case survolée s'allume en blanc et fait son petit bruit, un clic
     envoie une onde de cases autour de lui.
     ====================================================================== */
  var canvas = document.querySelector('[data-tiles]');
  var g = canvas.getContext('2d');
  var W = 0, H = 0, size = 0, cols = 0, rows = 0;
  var litUntil = [];        // par case : allumée jusqu'à (ms), Infinity tant qu'on la survole
  var active = {};          // cases en train de briller ou de s'éteindre
  var hovered = -1;
  var drawing = false;

  // Les fenêtres sur le fond (la section vive, les encadrés à cases) cachent le canvas :
  // chacune a son propre calque, sous son contenu, où l'on redessine les cases allumées.
  var wins = [].map.call(document.querySelectorAll('.window, .band--vivid'), function (el) {
    var c = document.createElement('canvas');
    c.className = 'tiles-win';
    c.setAttribute('aria-hidden', 'true');
    el.insertBefore(c, el.firstChild);
    return { el: el, c: c, g: c.getContext('2d'), w: 0, h: 0, dirty: false };
  });
  function sizeWins(dpr) {
    wins.forEach(function (wn) {
      wn.w = wn.el.offsetWidth;
      wn.h = wn.el.offsetHeight;
      wn.c.width = Math.max(1, Math.round(wn.w * dpr));
      wn.c.height = Math.max(1, Math.round(wn.h * dpr));
      wn.g.setTransform(dpr, 0, 0, dpr, 0, 0);
      wn.dirty = true;
    });
  }
  // Une fenêtre qui change de taille (images chargées, texte qui passe à la ligne)
  if (window.ResizeObserver && wins.length) {
    var winSizer = new ResizeObserver(function () {
      sizeWins(Math.min(window.devicePixelRatio || 1, 2));
      if (typeof wake === 'function') wake();
    });
    wins.forEach(function (wn) { winSizer.observe(wn.el); });
  }

  function layout() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = canvas.clientWidth;
    H = canvas.clientHeight;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    sizeWins(dpr);
    size = tileSize();
    cols = Math.ceil(W / size);
    rows = Math.ceil(H / size);
    litUntil = new Array(cols * rows);
    for (var i = 0; i < litUntil.length; i++) litUntil[i] = -Infinity;
    active = {};
    hovered = -1;
    draw();
  }

  function draw() {
    var now = performance.now();
    g.clearRect(0, 0, W, H);
    var busy = false;
    var lit = [];
    for (var key in active) {
      var i = +key;
      var a = fadeAlpha(litUntil[i], now, LIT);
      if (a <= 0) { delete active[key]; continue; }
      busy = true;
      var tx = (i % cols) * size, ty = Math.floor(i / cols) * size;
      g.fillStyle = 'rgba(255, 255, 255, ' + a.toFixed(3) + ')';
      g.fillRect(tx, ty, size, size);
      lit.push(tx, ty, a);
    }
    drawWins(lit);
    g.fillStyle = 'rgba(255, 255, 255, 0.2)';
    for (var x = 0; x <= cols; x++) g.fillRect(Math.round(x * size), 0, 2, H);
    for (var y = 0; y <= rows; y++) g.fillRect(0, Math.round(y * size), W, 2);
    if (busy) requestAnimationFrame(draw);
    else drawing = false;
  }

  // Les mêmes cases, dans chaque fenêtre qu'elles touchent (en coordonnées de la fenêtre).
  function drawWins(lit) {
    for (var k = 0; k < wins.length; k++) {
      var wn = wins[k];
      var r = wn.el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > H || r.right < 0 || r.left > W) {
        if (wn.dirty) { wn.g.clearRect(0, 0, wn.w, wn.h); wn.dirty = false; }
        continue;
      }
      wn.g.clearRect(0, 0, wn.w, wn.h);
      wn.dirty = false;
      for (var j = 0; j < lit.length; j += 3) {
        var x = lit[j] - r.left, y = lit[j + 1] - r.top;
        if (x + size < 0 || y + size < 0 || x > r.width || y > r.height) continue;
        wn.g.fillStyle = 'rgba(255, 255, 255, ' + lit[j + 2].toFixed(3) + ')';
        wn.g.fillRect(x, y, size, size);
        wn.dirty = true;
      }
    }
  }

  function wake() {
    if (!drawing) { drawing = true; requestAnimationFrame(draw); }
  }

  function light(i, until) {
    if (i < 0 || i >= litUntil.length) return;
    if (litUntil[i] === Infinity) return;            // survolée : elle reste allumée
    litUntil[i] = Math.max(litUntil[i], until);
    active[i] = true;
    wake();
  }

  function tileAt(cx, cy) {
    var x = Math.floor(cx / size), y = Math.floor(cy / size);
    if (x < 0 || y < 0 || x >= cols || y >= rows) return -1;
    return y * cols + x;
  }

  // Le fond : là où il n'y a ni texte, ni image, ni carte, ni bouton. Dans une fenêtre
  // sur le fond (la section vive, un encadré à cases), tout ce qui n'est pas son contenu.
  var CONTENT = 'a, button, p, h1, h2, h3, h4, li, img, video, figure, label, input, iframe, canvas';
  var SOLID = '.band, .card, .hero--full, .stage, .strip, .site-header, .site-footer, .lightbox, ' +
              '.play, .prize, ' + CONTENT;
  function isBackground(el) {
    if (!el || el.nodeType !== 1) return false;
    var win = el.closest('.window, .band--vivid');
    if (win) {
      for (var n = el; n && n !== win; n = n.parentElement) if (n.matches(CONTENT)) return false;
      return true;
    }
    return !el.closest(SOLID);
  }

  function hover(i) {
    if (i === hovered) return;
    var now = performance.now();
    if (hovered >= 0) { litUntil[hovered] = now; active[hovered] = true; }
    hovered = i;
    if (i >= 0) { litUntil[i] = Infinity; active[i] = true; playHover(); }
    wake();
  }

  // Les cases d'une onde, anneau par anneau autour de (ox, oy).
  function rings(ox, oy, nCols, nRows) {
    var out = [];
    for (var y = Math.max(0, oy - RADIUS); y <= Math.min(nRows - 1, oy + RADIUS); y++) {
      for (var x = Math.max(0, ox - RADIUS); x <= Math.min(nCols - 1, ox + RADIUS); x++) {
        var d = Math.sqrt((x - ox) * (x - ox) + (y - oy) * (y - oy));
        if (d > RADIUS) continue;
        var r = Math.floor(d);
        (out[r] = out[r] || []).push(y * nCols + x);
      }
    }
    return out;
  }

  function ripple(cx, cy) {
    rings(Math.floor(cx / size), Math.floor(cy / size), cols, rows).forEach(function (ring, r) {
      setTimeout(function () {
        var until = performance.now() + FLASH;
        ring.forEach(function (i) { if (i !== hovered) light(i, until); });
      }, r * RING_DELAY);
    });
  }

  var lastX = -1, lastY = -1;
  window.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse') return;
    lastX = e.clientX; lastY = e.clientY;
    hover(!still() && isBackground(e.target) ? tileAt(e.clientX, e.clientY) : -1);
  }, { passive: true });
  root.addEventListener('pointerleave', function () { hover(-1); });
  window.addEventListener('blur', function () { hover(-1); });
  window.addEventListener('scroll', function () {
    for (var k in active) { wake(); break; }
    if (hovered < 0 || lastX < 0) return;
    if (!isBackground(document.elementFromPoint(lastX, lastY))) hover(-1);
  }, { passive: true });

  document.addEventListener('click', function (e) {
    if (still() || !isBackground(e.target)) return;
    playClick();
    ripple(e.clientX, e.clientY);
  });

  var resizers = [layout];
  var resizeTimer;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () { resizers.forEach(function (f) { f(); }); }, 120);
  });
  layout();

  var soundBtn = document.querySelector('[data-sound]');
  if (soundBtn) {
    var showSound = function () { soundBtn.setAttribute('aria-pressed', String(soundOn)); };
    soundBtn.addEventListener('click', function () {
      soundOn = !soundOn;
      try { localStorage.setItem('uc-sound', soundOn ? 'on' : 'off'); } catch (err) { /* tant pis */ }
      showSound();
      say(soundOn ? T('Son des cases activé', 'Tile sounds on') : T('Son des cases coupé', 'Tile sounds off'));
    });
    showSound();
  }

  /* ======================================================================
     La scène du haut des pages : les bandes-annonces en entier (ou des
     captures), sous la même grille de cases. Au début, les cases aux
     couleurs du site couvrent tout puis s'effacent en vague ; à la fin
     d'une bande-annonce ou sur un clic, celle qu'on regardait se découpe en
     cases qui rétrécissent en vague autour du clic, sur la suivante qui joue
     déjà dessous : les deux jouent en même temps.
     ====================================================================== */
  var INTRO_SPREAD = 1100, INTRO_DUR = 460;    // la toute première fois
  var SWAP_SPREAD = 720, SWAP_DUR = 520;       // d'une vidéo à l'autre : ses cases rétrécissent autour du clic
  var JITTER = 140;
  var HOLD = 4500;                             // une capture reste ce temps-là
  var SEEK_STEP = 5;                           // s, une flèche du clavier sur la barre

  function easeInOut(p) { return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
  function clock(t) {
    t = Math.max(0, Math.floor(t || 0));
    return Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2);
  }

  function Stage(el) {
    var fx = el.querySelector('.stage__fx');
    var c = fx.getContext('2d');
    var hero = el.closest('.hero') || el;
    var srcs = Array.prototype.slice.call(el.querySelectorAll('.stage__src'));
    var sndBtn = hero.querySelector('[data-stage-sound]');
    var playBtn = hero.querySelector('[data-stage-play]');
    var fullBtn = hero.querySelector('[data-stage-full]');
    var seek = hero.querySelector('[data-stage-seek]');
    var nameEl = hero.querySelector('[data-stage-name]');
    var linkEl = hero.querySelector('[data-stage-link]');
    var many = srcs.length > 1;

    var sw = 0, sh = 0, ss = 0, sc = 0, sr = 0, grad = null;
    var lit = [], on = {}, over = -1;
    var covered = true, trans = null, running = false;
    var cur = 0, switching = false, revealed = false;
    var inView = true, sound = false, dragging = false;
    var holdTimer = null, holdLeft = 0, holdStart = 0;
    var paused = still();                        // mis en pause (le bouton, ou les animations coupées)
    if (many) el.classList.add('is-many');

    function isVideo(s) { return s && s.tagName === 'VIDEO'; }

    // Quand chaque case part : en diagonale, ou en rond autour d'un point (en cases).
    function delays(spread, from) {
      var d = new Array(sc * sr);
      var far = 1;
      if (from) {
        far = Math.max(
          Math.hypot(from.x, from.y), Math.hypot(sc - from.x, from.y),
          Math.hypot(from.x, sr - from.y), Math.hypot(sc - from.x, sr - from.y));
      }
      for (var y = 0; y < sr; y++) {
        for (var x = 0; x < sc; x++) {
          d[y * sc + x] = from
            ? (Math.hypot(x + 0.5 - from.x, y + 0.5 - from.y) / far) * spread + Math.random() * 40
            : ((x / sc) * 0.72 + (1 - y / Math.max(1, sr - 1)) * 0.28) * spread + Math.random() * JITTER;
        }
      }
      return d;
    }

    function size2() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      sw = el.clientWidth;
      sh = el.clientHeight;
      fx.width = Math.round(sw * dpr);
      fx.height = Math.round(sh * dpr);
      c.setTransform(dpr, 0, 0, dpr, 0, 0);
      ss = tileSize();
      sc = Math.max(1, Math.ceil(sw / ss));
      sr = Math.max(1, Math.ceil(sh / ss));
      // Le dégradé à 135°, comme celui du fond de la scène en CSS
      grad = c.createLinearGradient((sw - sh) / 4, (sh - sw) / 4, (3 * sw + sh) / 4, (3 * sh + sw) / 4);
      grad.addColorStop(0, '#ff8597');
      grad.addColorStop(0.45, '#ffbda6');
      grad.addColorStop(1, '#9576e3');
      lit = new Array(sc * sr);
      for (var i = 0; i < lit.length; i++) lit[i] = -Infinity;
      on = {};
      over = -1;
      if (trans) trans.delay = delays(trans.spread, trans.from);
      kick();
    }

    // Un carré centré en (cx, cy), de demi-côté h, ajouté au tracé en cours.
    function square(cx, cy, h) { c.rect(cx - h, cy - h, h * 2, h * 2); }

    // D'une vidéo à l'autre : celle qu'on quitte reste par-dessus, découpée (clip-path) en cases
    // qui rétrécissent en vague autour du point de départ, comme celles de l'ouverture ; la
    // suivante joue déjà dessous. Elle reste dans la page tout du long : les deux défilent.
    function swapFrame(t, now) {
      var parts = [], glints = [];
      for (var i = 0; i < sc * sr; i++) {
        var p = clamp01((now - t.t0 - t.delay[i]) / t.dur);
        if (p >= 1) continue;
        var tx = i % sc, ty = Math.floor(i / sc);
        var half = ss * (1 - easeInOut(p)) / 2 + (p === 0 ? 0.5 : 0);
        if (half <= 0.2) continue;
        var cx = tx * ss + ss / 2, cy = ty * ss + ss / 2;
        var w = (half * 2).toFixed(1);
        parts.push('M' + (cx - half).toFixed(1) + ' ' + (cy - half).toFixed(1) + 'h' + w + 'v' + w + 'h-' + w + 'z');
        if (p > 0) glints.push(cx, cy, half, Math.sin(p * Math.PI) * 0.45);
      }
      t.media.style.clipPath = parts.length ? 'path("' + parts.join('') + '")' : 'inset(50%)';
      for (var g = 0; g < glints.length; g += 4) {
        c.beginPath();
        square(glints[g], glints[g + 1], glints[g + 2]);
        c.fillStyle = 'rgba(255, 255, 255, ' + glints[g + 3].toFixed(3) + ')';
        c.fill();
      }
    }

    function frame() {
      var now = performance.now();
      c.clearRect(0, 0, sw, sh);
      var busy = false;
      var t = trans;
      if (t && t.media) {
        swapFrame(t, now);
        busy = true;
        if (now >= t.end) {
          trans = null;
          if (t.done) t.done();
        }
      } else if (t || covered) {
        var glints = [];
        c.beginPath();
        for (var i = 0; i < sc * sr; i++) {
          var s = 1, p = 1;
          var tx = i % sc, ty = Math.floor(i / sc);
          if (t) {
            p = clamp01((now - t.t0 - t.delay[i]) / t.dur);
            var e = easeInOut(p);
            s = t.dir === 1 ? e : 1 - e;
          }
          if (s <= 0.002) continue;
          var half = ss * s / 2;
          var cx = tx * ss + ss / 2, cy = ty * ss + ss / 2;
          square(cx, cy, half);
          if (t && p > 0 && p < 1) glints.push(cx, cy, half, Math.sin(p * Math.PI) * 0.55);
        }
        c.fillStyle = grad;
        c.fill();
        for (var g = 0; g < glints.length; g += 4) {
          c.beginPath();
          square(glints[g], glints[g + 1], glints[g + 2]);
          c.fillStyle = 'rgba(255, 255, 255, ' + glints[g + 3].toFixed(3) + ')';
          c.fill();
        }
        if (t) {
          busy = true;
          if (now >= t.end) {
            covered = t.dir === 1;
            trans = null;
            if (t.done) t.done();
          }
        }
      }
      for (var key in on) {
        var k = +key;
        var al = fadeAlpha(lit[k], now, 0.32);
        if (al <= 0) { delete on[key]; continue; }
        busy = true;
        c.fillStyle = 'rgba(255, 255, 255, ' + al.toFixed(3) + ')';
        c.fillRect((k % sc) * ss, Math.floor(k / sc) * ss, ss, ss);
      }
      c.fillStyle = (covered && !trans) ? 'rgba(255, 255, 255, 0.22)' : 'rgba(255, 255, 255, 0.14)';
      for (var x = 0; x <= sc; x++) c.fillRect(Math.round(x * ss), 0, 2, sh);
      for (var y = 0; y <= sr; y++) c.fillRect(0, Math.round(y * ss), sw, 2);
      if (busy) requestAnimationFrame(frame);
      else running = false;
    }

    function kick() {
      if (!running) { running = true; requestAnimationFrame(frame); }
    }

    function run(dir, spread, dur, done, from, media) {
      var t0 = performance.now();
      trans = {
        dir: dir, t0: t0, spread: spread, dur: dur, from: from || null, media: media || null,
        delay: delays(spread, from), end: t0 + spread + (from ? 40 : JITTER) + dur, done: done
      };
      kick();
    }

    /* ---- Lecture ---- */
    function playV(v) {
      var p = v.play();
      if (p && p.catch) {
        p.catch(function () {
          // Le navigateur refuse le son sans geste : on repart sans le son.
          if (!v.muted) { v.muted = true; sound = false; showSnd(); v.play().catch(noop); }
        });
      }
    }

    function visible() { return inView && !document.hidden; }

    function clearHold() { clearTimeout(holdTimer); holdTimer = null; holdLeft = 0; }
    function resumeHold() {
      if (!many || holdLeft <= 0 || holdTimer || !visible() || switching || paused) return;
      holdStart = performance.now();
      holdTimer = setTimeout(function () { holdTimer = null; holdLeft = 0; next(); }, holdLeft);
    }
    function pauseHold() {
      if (!holdTimer) return;
      clearTimeout(holdTimer);
      holdTimer = null;
      holdLeft = Math.max(0, holdLeft - (performance.now() - holdStart));
    }

    // Le nom de la vidéo et son lien changent avec elle.
    function showName(s, animate) {
      if (nameEl && s.getAttribute('data-name')) {
        nameEl.textContent = s.getAttribute('data-name');
        if (animate) {
          nameEl.classList.remove('is-new');
          void nameEl.offsetWidth;
          nameEl.classList.add('is-new');
        }
      }
      if (linkEl && s.getAttribute('data-href')) {
        linkEl.href = s.getAttribute('data-href');
        linkEl.textContent = s.getAttribute('data-more') || T('Voir le jeu', 'See the game');
      }
    }

    function show(n, named, keepOld) {
      var old = srcs[cur];
      if (isVideo(old) && n !== cur && !keepOld) old.pause();
      srcs.forEach(function (s, i) { s.classList.toggle('is-on', i === n); });
      var animate = n !== cur && !named;
      cur = n;
      var s = srcs[n];
      if (keepOld) {
        // La nouvelle arrive de près et recule à sa place, dans les trous des cases
        s.classList.add('is-punch');
        void s.offsetWidth;
        requestAnimationFrame(function () { s.classList.remove('is-punch'); });
      }
      if (isVideo(s)) {
        s.muted = !sound;
        if (s.preload !== 'auto') s.preload = 'auto';
        if (visible() && !paused) playV(s);
        // La suivante se prépare pendant qu'on regarde celle-ci.
        var nx = srcs[(n + 1) % srcs.length];
        if (many && isVideo(nx) && nx.preload !== 'auto') nx.preload = 'auto';
      } else {
        holdLeft = +s.getAttribute('data-hold') || HOLD;
        resumeHold();
      }
      if (!named) showName(s, animate);
      showSnd();
      showPlay();
      progress();
    }

    // Sans point de départ (la fin d'une bande-annonce), elle arrive du coin en bas à droite.
    function go(n, from) {
      if (switching || n === cur || !revealed) return;
      switching = true;
      clearHold();
      var old = srcs[cur], nu = srcs[n];
      from = from || { x: sc, y: sr };
      if (isVideo(nu)) {
        try { nu.currentTime = 0; } catch (err) { /* pas encore chargée */ }
      }
      if (still()) {                             // animations coupées : on passe d'un coup
        show(n);
        switching = false;
        return;
      }
      if (isVideo(old)) old.muted = true;        // une seule bande-son à la fois
      old.classList.add('is-top');
      old.style.clipPath = 'none';
      showName(nu, true);                        // le nom change dès le clic
      show(n, true, true);                       // la nouvelle, dessous, joue déjà
      run(-1, SWAP_SPREAD, SWAP_DUR, function () {
        old.classList.remove('is-top');
        old.style.clipPath = '';
        if (isVideo(old)) old.pause();
        switching = false;
        resumeHold();
      }, from, old);
    }
    function next(from) { if (many) go((cur + 1) % srcs.length, from); }

    /* ---- La barre de lecture : elle suit la vidéo, on la glisse pour avancer ---- */
    function progress() {
      if (!seek) return;
      var s = srcs[cur];
      if (!isVideo(s)) return;
      var d = s.duration || 0;
      if (!dragging) seek.style.setProperty('--p', d ? (s.currentTime / d).toFixed(4) : '0');
      seek.setAttribute('aria-valuenow', String(Math.round(d ? s.currentTime / d * 100 : 0)));
      seek.setAttribute('aria-valuetext', clock(s.currentTime) + T(' sur ', ' of ') + clock(d));
    }

    function seekTo(frac) {
      var s = srcs[cur];
      if (!isVideo(s) || !s.duration) return;
      frac = clamp01(frac);
      seek.style.setProperty('--p', frac.toFixed(4));
      try { s.currentTime = frac * s.duration; } catch (err) { /* pas encore chargée */ }
      progress();
    }

    if (seek) {
      var fracAt = function (e) {
        var r = seek.getBoundingClientRect();
        return clamp01((e.clientX - r.left) / r.width);
      };
      seek.addEventListener('pointerdown', function (e) {
        if (e.button > 0 || switching) return;
        e.preventDefault();
        dragging = true;
        seek.classList.add('is-dragging');
        try { seek.setPointerCapture(e.pointerId); } catch (err) { /* tant pis */ }
        seek.style.setProperty('--p', fracAt(e).toFixed(4));
      });
      seek.addEventListener('pointermove', function (e) {
        if (!dragging) return;
        var f = fracAt(e);
        seek.style.setProperty('--p', f.toFixed(4));
        var s = srcs[cur];
        if (isVideo(s) && s.duration && s.fastSeek) s.fastSeek(f * s.duration);
      });
      var endDrag = function (e) {
        if (!dragging) return;
        dragging = false;
        seek.classList.remove('is-dragging');
        seekTo(fracAt(e));
      };
      seek.addEventListener('pointerup', endDrag);
      seek.addEventListener('pointercancel', function () {
        dragging = false;
        seek.classList.remove('is-dragging');
        progress();
      });
      seek.addEventListener('keydown', function (e) {
        var s = srcs[cur];
        if (!isVideo(s) || !s.duration) return;
        var t = null;
        if (e.key === 'ArrowRight' || e.key === 'ArrowUp') t = s.currentTime + SEEK_STEP;
        else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') t = s.currentTime - SEEK_STEP;
        else if (e.key === 'Home') t = 0;
        else if (e.key === 'End') t = s.duration - 0.5;
        if (t === null) return;
        e.preventDefault();
        seekTo(t / s.duration);
      });
    }

    srcs.forEach(function (s, i) {
      if (!isVideo(s)) return;
      s.addEventListener('timeupdate', function () { if (i === cur) progress(); });
      s.addEventListener('durationchange', function () { if (i === cur) progress(); });
      s.addEventListener('ended', function () {
        if (i !== cur || !many) return;
        if (fullscreenOf() === s) exitFull();
        next();
      });
      s.addEventListener('error', function () { if (i === cur && many) setTimeout(next, 1500); });
      s.addEventListener('volumechange', function () {
        if (i !== cur || switching) return;      // l'ancienne qu'on coupe pendant le passage
        sound = !s.muted && s.volume > 0;
        showSnd();
      });
    });

    /* ---- Le son ---- */
    function showSnd() {
      if (!sndBtn) return;
      var s = srcs[cur];
      sndBtn.hidden = !(isVideo(s) && s.getAttribute('data-audio') !== '0');
      sndBtn.setAttribute('aria-pressed', String(sound));
      var label = sound ? T('Couper le son', 'Mute') : T('Mettre le son', 'Unmute');
      sndBtn.setAttribute('aria-label', label);
      sndBtn.title = label;
    }
    if (sndBtn) {
      sndBtn.addEventListener('click', function () {
        var s = srcs[cur];
        sound = !sound;
        if (isVideo(s)) {
          s.muted = !sound;
          if (sound && s.volume === 0) s.volume = 1;
          playV(s);
        }
        showSnd();
      });
    }

    /* ---- Lecture et pause ---- */
    function showPlay() {
      if (!playBtn) return;
      if (paused) playBtn.setAttribute('data-paused', ''); else playBtn.removeAttribute('data-paused');
      var label = paused ? T('Lecture', 'Play') : T('Pause', 'Pause');
      playBtn.setAttribute('aria-label', label);
      playBtn.title = label;
    }
    function setPaused(p) {
      paused = p;
      var s = srcs[cur];
      if (paused) {
        if (isVideo(s)) s.pause();
        pauseHold();
      } else {
        if (!revealed) reveal();
        if (isVideo(s) && visible()) playV(s);
        if (!isVideo(s)) { if (holdLeft <= 0) holdLeft = +s.getAttribute('data-hold') || HOLD; resumeHold(); }
      }
      showPlay();
    }
    if (playBtn) playBtn.addEventListener('click', function () { setPaused(!paused); });
    // Les animations coupées (ou rallumées) depuis les réglages ; un autre réglage n'y touche pas
    var wasStill = still();
    root.addEventListener('uc-a11y', function () {
      if (still() === wasStill) return;
      wasStill = still();
      setPaused(wasStill);
    });

    /* ---- Le plein écran : la vidéo seule, avec ses commandes et le son ---- */
    function fullscreenOf() { return document.fullscreenElement || document.webkitFullscreenElement || null; }
    function exitFull() {
      var f = document.exitFullscreen || document.webkitExitFullscreen;
      if (f) { var p = f.call(document); if (p && p.catch) p.catch(noop); }
    }
    // Là où le plein écran est refusé : la même vidéo en grand dans la visionneuse,
    // au même moment, avec le son ; la scène continue sans le son derrière.
    function bigView(s) {
      s.controls = false;
      if (!lightbox) return;
      var v = document.createElement('video');
      v.src = s.currentSrc || s.querySelector('source').src;
      v.poster = s.poster;
      v.controls = true;
      v.playsInline = true;
      var at = s.currentTime;
      v.addEventListener('loadedmetadata', function () { try { v.currentTime = at; } catch (err) { /* tant pis */ } }, { once: true });
      sound = false;
      s.muted = true;
      showSnd();
      openLightbox(v, fullBtn);
      var p = v.play();
      if (p && p.catch) p.catch(noop);
    }
    if (fullBtn) {
      fullBtn.addEventListener('click', function () {
        var s = srcs[cur];
        if (!isVideo(s)) return;
        sound = true;
        s.muted = false;
        if (s.volume === 0) s.volume = 1;
        s.controls = true;
        showSnd();
        playV(s);
        if (s.requestFullscreen) {
          var settled = false;
          s.requestFullscreen().then(function () { settled = true; }, function () { settled = true; bigView(s); });
          setTimeout(function () { if (!settled && fullscreenOf() !== s) { settled = true; bigView(s); } }, 900);
        } else if (s.webkitRequestFullscreen) {
          s.webkitRequestFullscreen();
        } else if (s.webkitEnterFullscreen) {
          s.webkitEnterFullscreen();     // iPhone
        } else {
          bigView(s);
        }
      });
    }
    function leftFull() {
      if (fullscreenOf()) return;
      srcs.forEach(function (s) { if (isVideo(s)) s.controls = false; });
    }
    document.addEventListener('fullscreenchange', leftFull);
    document.addEventListener('webkitfullscreenchange', leftFull);
    srcs.forEach(function (s) { if (isVideo(s)) s.addEventListener('webkitendfullscreen', function () { s.controls = false; }); });

    /* ---- En pause quand on ne la voit pas ---- */
    function sync() {
      var s = srcs[cur];
      if (visible()) {
        if (isVideo(s) && revealed && !paused) playV(s);
        resumeHold();
      } else {
        if (isVideo(s) && fullscreenOf() !== s) s.pause();
        pauseHold();
      }
    }
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting;
        sync();
      }, { threshold: 0.05 }).observe(el);
    }
    document.addEventListener('visibilitychange', sync);

    /* ---- Les cases sous la souris ; un clic passe à la suivante (ou fait son onde) ---- */
    function pointIn(e) {
      var r = el.getBoundingClientRect();
      var x = (e.clientX - r.left) / ss, y = (e.clientY - r.top) / ss;
      if (x < 0 || y < 0 || x >= sc || y >= sr) return null;
      return { x: x, y: y };
    }
    function tileOf(e) {
      var pt = pointIn(e);
      return pt ? Math.floor(pt.y) * sc + Math.floor(pt.x) : -1;
    }
    function onStage(e) { return !e.target.closest('a, button, video[controls], [data-stage-seek]'); }
    function hoverTile(i) {
      if (i === over) return;
      var now = performance.now();
      if (over >= 0) { lit[over] = now; on[over] = true; }
      over = i;
      if (i >= 0) { lit[i] = Infinity; on[i] = true; playHover(); }
      kick();
    }
    hero.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse' || dragging) return;
      hoverTile(!still() && onStage(e) ? tileOf(e) : -1);
    });
    hero.addEventListener('pointerleave', function () { hoverTile(-1); });
    hero.addEventListener('click', function (e) {
      if (!onStage(e)) return;
      var pt = pointIn(e);
      if (!pt) return;
      playClick();
      if (many) {
        if (!switching && revealed) next(pt);
        return;
      }
      if (still()) return;
      var i = Math.floor(pt.y) * sc + Math.floor(pt.x);
      rings(i % sc, Math.floor(i / sc), sc, sr).forEach(function (ring, r) {
        setTimeout(function () {
          var until = performance.now() + FLASH;
          ring.forEach(function (j) {
            if (j === over || j >= lit.length) return;
            lit[j] = Math.max(lit[j], until);
            on[j] = true;
          });
          kick();
        }, r * RING_DELAY);
      });
    });

    /* ---- Le début : tout est couvert, puis les cases s'effacent sur la première ---- */
    resizers.push(size2);
    size2();
    el.classList.add('is-live');
    show(0);

    function reveal() {
      if (revealed) return;
      revealed = true;
      if (still()) {                             // animations coupées : les cases s'en vont d'un coup
        covered = false;
        kick();
        sync();
        return;
      }
      switching = true;                          // pas de clic qui coupe l'ouverture
      sync();
      run(-1, INTRO_SPREAD, INTRO_DUR, function () { switching = false; resumeHold(); });
    }
    showPlay();
    var first = srcs[0];
    if (isVideo(first)) {
      if (first.readyState >= 2) setTimeout(reveal, 150);
      else first.addEventListener('loadeddata', reveal, { once: true });
    } else if (first.complete) {
      setTimeout(reveal, 150);
    } else {
      first.addEventListener('load', reveal, { once: true });
    }
    setTimeout(reveal, 1600);   // au pire, on n'attend pas plus
  }

  /* ---------------------------------------------------------------------------------------
     Les images d'un petit jeu : une à la fois, un point chacune. On clique un point, ou l'image
     pour la suivante, ou on la fait glisser au doigt ; sinon elles défilent seules.
     --------------------------------------------------------------------------------------- */
  function Slider(el) {
    var track = el.querySelector('.slider__track');
    var slides = Array.prototype.slice.call(el.querySelectorAll('.slider__slide'));
    var dots = Array.prototype.slice.call(el.querySelectorAll('.slider__dots button'));
    var n = slides.length, at = 0, timer = 0, held = false, touched = false;
    if (n < 2) return;
    slides.forEach(function (sl, i) {
      sl.style.setProperty('--i', i);
      sl.setAttribute('role', 'group');
      sl.setAttribute('aria-roledescription', T('image', 'slide'));
      sl.setAttribute('aria-label', (i + 1) + T(' sur ', ' of ') + n);
      if (i) sl.setAttribute('aria-hidden', 'true');
    });
    el.setAttribute('data-ready', '');

    function go(i) {
      at = (i + n) % n;
      track.style.setProperty('--at', at);
      dots.forEach(function (d, k) {
        if (k === at) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current');
      });
      slides.forEach(function (sl, k) {
        if (k === at) sl.removeAttribute('aria-hidden'); else sl.setAttribute('aria-hidden', 'true');
      });
      // the next one loaded ahead, so it never slides in empty
      var next = slides[(at + 1) % n].querySelector('img');
      if (next && next.loading === 'lazy') next.loading = 'eager';
      later();
    }
    // Elles défilent seules tant qu'on n'y a pas touché (jamais avec les animations coupées).
    function later() {
      clearTimeout(timer);
      if (!held && !touched && !still()) timer = setTimeout(function () { go(at + 1); }, 4500);
    }
    function pick(i) { touched = true; go(i); }

    dots.forEach(function (d, k) { d.addEventListener('click', function () { pick(k); }); });
    el.addEventListener('mouseenter', function () { held = true; clearTimeout(timer); });
    el.addEventListener('mouseleave', function () { held = false; later(); });
    el.addEventListener('focusin', function () { held = true; clearTimeout(timer); });
    el.addEventListener('focusout', function (e) { if (!el.contains(e.relatedTarget)) { held = false; later(); } });
    root.addEventListener('uc-a11y', later);

    // a click on the picture: the next one; a swipe: the one it was swiped toward
    var downX = null, downY = 0;
    track.addEventListener('pointerdown', function (e) { downX = e.clientX; downY = e.clientY; });
    track.addEventListener('pointerup', function (e) {
      if (downX === null) return;
      var dx = e.clientX - downX, dy = e.clientY - downY;
      downX = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) pick(at + (dx < 0 ? 1 : -1));
      else if (Math.abs(dx) < 8 && Math.abs(dy) < 8) pick(at + 1);
    });
    track.addEventListener('pointercancel', function () { downX = null; });

    // only while it's on screen
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { if (!held) later(); }
        else clearTimeout(timer);
      }).observe(el);
    } else later();
  }
  document.querySelectorAll('[data-slider]').forEach(Slider);

  document.querySelectorAll('[data-stage]').forEach(function (el) {
    if (el.querySelector('.stage__fx') && el.querySelector('.stage__src')) Stage(el);
  });

  /* ======================================================================
     Le reste de la page
     ====================================================================== */

  /* ---------- Menu des petits écrans ---------- */
  var toggle = document.querySelector('[data-nav-toggle]');
  var nav = document.querySelector('[data-nav]');
  var drop = document.querySelector('[data-drop]');
  var dropBtn = drop && drop.querySelector('button');

  function setDrop(open) {
    if (!drop) return;
    drop.classList.toggle('is-open', open);
    dropBtn.setAttribute('aria-expanded', String(open));
  }
  function setMenu(open) {
    if (!toggle || !nav) return;
    toggle.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('is-open', open);
    if (!open) setDrop(false);
  }

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      setMenu(toggle.getAttribute('aria-expanded') !== 'true');
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
  }

  /* ---------- Les réglages d'accessibilité (ceux de l'ancien site) ----------
     Retenus d'une visite à l'autre ; le petit script en tête de page les applique avant
     le premier affichage, celui-ci les montre et les change. */
  var A11Y = 'uc-a11y';
  var a11yBox = document.querySelector('[data-a11y]');
  var a11yBtn = a11yBox && a11yBox.querySelector('[data-a11y-toggle]');
  var a11yPanel = a11yBox && a11yBox.querySelector('.a11y__panel');
  var prefs = {};
  try { prefs = JSON.parse(localStorage.getItem(A11Y)) || {}; } catch (err) { prefs = {}; }

  function current(name) {
    if (name === 'motion') return prefs.motion || 'on';   // animées par défaut : « Non » les coupe
    if (name === 'contrast') return prefs.contrast || 'normal';
    if (name === 'text') return String(prefs.text || 1);
    if (name === 'dys') return prefs.dys ? 'on' : 'off';
    if (name === 'spacing') return prefs.spacing ? 'on' : 'off';
    return '';
  }
  function applyPrefs() {
    root.classList.toggle('a11y-still', current('motion') === 'off');
    root.classList.toggle('a11y-contrast', current('contrast') === 'high');
    root.classList.toggle('a11y-text-2', current('text') === '2');
    root.classList.toggle('a11y-text-3', current('text') === '3');
    root.classList.toggle('a11y-dys', current('dys') === 'on');
    root.classList.toggle('a11y-spacing', current('spacing') === 'on');
    if (a11yPanel) {
      a11yPanel.querySelectorAll('input[type="radio"]').forEach(function (r) {
        r.checked = current(r.name.replace('a11y-', '')) === r.value;
      });
    }
    var ev;
    try { ev = new Event('uc-a11y'); } catch (err) { ev = document.createEvent('Event'); ev.initEvent('uc-a11y', false, false); }
    root.dispatchEvent(ev);
    resizers.forEach(function (f) { f(); });   // la taille du texte change la hauteur des fenêtres à cases
  }
  function savePrefs() {
    try { localStorage.setItem(A11Y, JSON.stringify(prefs)); } catch (err) { /* tant pis */ }
  }
  function setA11y(open) {
    if (!a11yPanel) return;
    a11yPanel.hidden = !open;
    a11yBtn.setAttribute('aria-expanded', String(open));
    if (open) {
      setMenu(false);
      var first = a11yPanel.querySelector('input:checked, a, button');
      if (first) first.focus();
    }
  }
  if (a11yPanel) {
    a11yBtn.addEventListener('click', function () { setA11y(a11yPanel.hidden); });
    a11yPanel.addEventListener('change', function (e) {
      var r = e.target;
      if (r.type !== 'radio') return;
      var name = r.name.replace('a11y-', '');
      if (name === 'motion' || name === 'contrast') prefs[name] = r.value;
      else if (name === 'text') prefs.text = +r.value;
      else prefs[name] = r.value === 'on';
      savePrefs();
      applyPrefs();
    });
    var reset = a11yPanel.querySelector('[data-a11y-reset]');
    if (reset) {
      reset.addEventListener('click', function () {
        prefs = {};
        savePrefs();
        applyPrefs();
        say(T('Réglages remis par défaut', 'Settings reset'));
      });
    }
    a11yBox.addEventListener('focusout', function (e) {
      if (e.relatedTarget && !a11yBox.contains(e.relatedTarget)) setA11y(false);
    });
  }
  applyPrefs();

  /* ---------- Le menu des jeux ---------- */
  if (drop) {
    dropBtn.addEventListener('click', function () { setDrop(!drop.classList.contains('is-open')); });
    // À la souris, il s'ouvre au survol (sur grand écran seulement).
    var wide = window.matchMedia('(min-width: 1101px) and (hover: hover)');
    var closeTimer;
    drop.addEventListener('pointerenter', function (e) {
      if (e.pointerType !== 'mouse' || !wide.matches) return;
      clearTimeout(closeTimer);
      setDrop(true);
    });
    drop.addEventListener('pointerleave', function (e) {
      if (e.pointerType !== 'mouse' || !wide.matches) return;
      closeTimer = setTimeout(function () { setDrop(false); }, 180);
    });
    drop.addEventListener('focusout', function (e) {
      if (!drop.contains(e.relatedTarget)) setDrop(false);
    });
  }

  /* ---------- Le lien de la section qu'on lit (sur l'accueil) ----------
     « Jeux » s'allume sur la grille des jeux ; rien ne s'allume sur le haut. */
  var spyMap = {};
  if (nav) {
    Array.prototype.forEach.call(nav.querySelectorAll(':scope > a[href^="#"]'), function (a) {
      spyMap[a.getAttribute('href').slice(1)] = a;
    });
    if (dropBtn && document.getElementById('jeux') && !dropBtn.hasAttribute('data-current')) spyMap.jeux = dropBtn;
  }
  var spied = Object.keys(spyMap).concat(['haut'])
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);
  if ('IntersectionObserver' in window && spied.length > 1) {
    var currentId = null;
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) currentId = en.target.id; });
      Object.keys(spyMap).forEach(function (id) {
        var link = spyMap[id];
        var attr = link.tagName === 'BUTTON' ? 'data-current' : 'aria-current';
        if (id === currentId) link.setAttribute(attr, 'true');
        else link.removeAttribute(attr);
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    spied.forEach(function (s) { spy.observe(s); });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (lightbox && !lightbox.hidden) { closeLightbox(); return; }
    if (a11yPanel && !a11yPanel.hidden) { setA11y(false); a11yBtn.focus(); return; }
    if (drop && drop.classList.contains('is-open')) { setDrop(false); dropBtn.focus(); return; }
    if (nav && nav.classList.contains('is-open')) { setMenu(false); toggle.focus(); }
  });
  document.addEventListener('click', function (e) {
    if (a11yPanel && !a11yPanel.hidden && !e.target.closest('[data-a11y]')) setA11y(false);
    if (drop && drop.classList.contains('is-open') && !e.target.closest('[data-drop]')) setDrop(false);
    if (nav && nav.classList.contains('is-open') && !e.target.closest('[data-nav]') && !e.target.closest('[data-nav-toggle]')) setMenu(false);
  });

  /* ---------- Apparitions au défilement, en cascade dans une même grille ---------- */
  var reveals = document.querySelectorAll('.reveal');
  reveals.forEach(function (el) {
    var siblings = Array.prototype.filter.call(el.parentNode.children, function (ch) { return ch.classList.contains('reveal'); });
    var i = siblings.indexOf(el);
    if (siblings.length > 2) el.style.setProperty('--d', Math.min(i, 6) * 70 + 'ms');
  });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.1 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- La visionneuse : une bande-annonce ou une capture, en grand ---------- */
  var lightbox = document.querySelector('[data-lightbox]');
  var lightboxBody = lightbox && lightbox.querySelector('[data-lightbox-body]');
  var lightboxFrom = null;

  function openLightbox(node, from) {
    lightboxBody.innerHTML = '';
    lightboxBody.appendChild(node);
    lightbox.hidden = false;
    lightboxFrom = from;
    document.body.style.overflow = 'hidden';
    lightbox.querySelector('[data-lightbox-close]').focus();
  }
  function closeLightbox() {
    var v = lightboxBody.querySelector('video');
    if (v) v.pause();
    lightboxBody.innerHTML = '';
    lightbox.hidden = true;
    document.body.style.overflow = '';
    if (lightboxFrom) lightboxFrom.focus();
  }
  if (lightbox) {
    lightbox.addEventListener('keydown', function (e) {
      if (e.key !== 'Tab') return;
      var f = Array.prototype.filter.call(lightbox.querySelectorAll('button, video[controls], a[href]'),
        function (n) { return n.offsetParent !== null; });
      if (!f.length) return;
      var a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    });
    lightbox.addEventListener('click', function (e) {
      if (e.target.closest('[data-lightbox-close]') || !e.target.closest('img, video')) closeLightbox();
    });
    document.addEventListener('click', function (e) {
      var tr = e.target.closest('[data-trailer]');
      if (tr) {
        e.preventDefault();
        var v = document.createElement('video');
        v.src = tr.getAttribute('data-src');
        v.controls = true;
        v.autoplay = true;
        v.playsInline = true;
        var poster = tr.querySelector('img');
        if (poster) v.poster = poster.getAttribute('src');
        openLightbox(v, tr);
        var p = v.play();
        if (p && p.catch) p.catch(noop);
        return;
      }
      var shot = e.target.closest('[data-shot]');
      if (shot) {
        e.preventDefault();
        var img = new Image();
        img.src = shot.getAttribute('href');
        var thumb = shot.querySelector('img');
        img.alt = thumb ? thumb.alt : '';
        openLightbox(img, shot);
      }
    });
  }

  /* ---------- Les jeux du navigateur : chargés au clic, dans la page ---------- */
  document.querySelectorAll('[data-play]').forEach(function (box) {
    var start = box.querySelector('.play__start');
    start.addEventListener('click', function () {
      var frame = document.createElement('iframe');
      frame.src = start.getAttribute('data-src');
      frame.title = start.querySelector('img').getAttribute('alt');
      frame.allow = 'fullscreen; autoplay; gamepad';
      frame.setAttribute('allowfullscreen', '');
      start.replaceWith(frame);
      box.classList.add('is-on');
      frame.focus();
    });
    var full = box.querySelector('[data-fullscreen]');
    if (full) {
      full.addEventListener('click', function () {
        var el = box.querySelector('iframe') || box;
        var goFull = el.requestFullscreen || el.webkitRequestFullscreen;
        if (goFull) goFull.call(el);
      });
    }
  });

  /* ---------- Petit message en bas de l'écran ---------- */
  var toast = document.querySelector('[data-toast]');
  var toastTimer;
  function say(text) {
    if (!toast) return;
    toast.textContent = text;
    toast.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('is-on'); }, 2200);
  }

  /* ---------- Copier l'adresse e-mail ---------- */
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy');
      var done = function () { say(T('Adresse copiée !', 'Address copied!')); };
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text); done(); });
      } else { fallbackCopy(text); done(); }
    });
  });
  function fallbackCopy(text) {
    var area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    try { document.execCommand('copy'); } catch (err) { /* rien */ }
    area.remove();
  }

  /* ---------- Année du pied de page ---------- */
  var year = document.querySelector('[data-year]');
  if (year) year.textContent = new Date().getFullYear();
})();
