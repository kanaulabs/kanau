/* 「5 分でわかる Kanau」の動き(2026-12-25)。頁の組み立ては docs/site/start_page.py。
   - 本筋の動画(data-auto)は、画面に入ったら頭から再生する。2 本入る背の高い窓では、真ん中に近い 1 本だけ
   - 便利な機能は、開いた時に止め絵を付け、画面に入ったら頭から再生する。閉じたら止める。頁の住所の # で名指しされた機能は、開いて見せる
   - どの動画も、画面から出たら止める(開いたままの機能が、見えない所で回り続けていた)
   - 「動きを減らす」の端末では自動で再生しない(押せば再生する)
   - 0.5× / 1× は頁の動画ぜんぶに効く
   スクリプトが動かない端末では、手順の文と本筋の止め絵がそのまま読める。 */
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var printing = false;
  var videos = [].slice.call(document.querySelectorAll('.start video'));
  if (!videos.length) return;
  function key(v) { return v.closest('.clip').querySelector('.pp'); }
  // 止める鍵の字を動画の状態に合わせる(省電力モードで自動再生が止められたら「再生」のまま)
  function sync(v) { var b = key(v); b.textContent = v.paused ? b.dataset.play : b.dataset.pause; }
  function play(v) { var p = v.play(); if (p && p.catch) p.catch(function () { sync(v); }); }
  function picture(v) { if (v.dataset.poster) { v.poster = v.dataset.poster; delete v.dataset.poster; } }
  // 読む人が自分で止めた動画は、画面に出入りしても勝手に始めない。自分で始めた動画は、隣の動画に譲らせない
  function flip(v) { if (v.paused) { v.dataset.held = ''; v.dataset.chosen = '1'; play(v); } else { v.dataset.held = '1'; v.dataset.chosen = ''; v.pause(); } }

  videos.forEach(function (v) {
    v.addEventListener('play', function () { sync(v); });
    v.addEventListener('pause', function () { sync(v); });
    v.addEventListener('click', function () { flip(v); });
    key(v).addEventListener('click', function () { flip(v); });
    sync(v);
  });

  var shown = new Map();   // 動画 → いま画面に入っている割合
  function away(v) { var r = v.getBoundingClientRect(); return Math.abs(r.top + r.height / 2 - innerHeight / 2); }
  function pick() {
    if (reduce || printing) return;
    var best = null;
    videos.forEach(function (v) {
      if (v.hasAttribute('data-auto') && !v.dataset.held && (shown.get(v) || 0) >= 0.55 && (!best || away(v) < away(best))) best = v;
    });
    if (!best) return;
    videos.forEach(function (v) { if (v !== best && v.hasAttribute('data-auto') && !v.dataset.chosen && !v.paused) v.pause(); });
    if (best.paused) { best.currentTime = 0; play(best); }
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) {
        var v = x.target;
        shown.set(v, x.isIntersecting ? x.intersectionRatio : 0);
        if (!x.isIntersecting) { v.dataset.chosen = ''; if (!v.paused) v.pause(); }
        // 開いた機能の動画は、開いて見えた時に頭から、画面に戻った時は続きから
        else if (!v.hasAttribute('data-auto') && x.intersectionRatio >= 0.55 && v.paused && !v.dataset.held && !reduce && !printing) play(v);
      });
      pick();
    }, { threshold: [0, 0.25, 0.55, 0.8, 1] });
    videos.forEach(function (v) { io.observe(v); });
  }

  // 0.5× / 1× —— 1 つ押すと、頁の動画がみな同じ速さになる
  var rates = [].slice.call(document.querySelectorAll('.speed button[data-rate]'));
  rates.forEach(function (b) {
    b.addEventListener('click', function () {
      var r = parseFloat(b.dataset.rate);
      videos.forEach(function (v) { v.defaultPlaybackRate = r; v.playbackRate = r; });
      rates.forEach(function (o) { o.setAttribute('aria-pressed', String(o.dataset.rate === b.dataset.rate)); });
    });
  });

  var shelves = [].slice.call(document.querySelectorAll('.handy details'));
  shelves.forEach(function (d) {
    d.addEventListener('toggle', function () {
      var v = d.querySelector('video');
      if (!v) return;
      if (!d.open) { v.pause(); return; }
      picture(v);
      v.dataset.held = ''; v.currentTime = 0;   // 再生は、動画が画面に入った時に上の observer が始める(開いた行が窓の下端なら、見えてから)
    });
  });

  // …#zen-fader のような住所で来たら、その機能を開いて見せる(閉じたままだと、何も起きなかったように見える)
  function openHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    var d = id && document.getElementById(id);
    if (d && d.tagName === 'DETAILS') { d.open = true; d.scrollIntoView(); }
  }
  addEventListener('hashchange', openHash);
  // 同じリンクをもう一度押すと住所は変わらず、hashchange が来ない。閉じた機能が開かないままになるので、押した時にも見る
  document.addEventListener('click', function (x) { if (x.target.closest && x.target.closest('.start a[href^="#"]')) setTimeout(openHash); });
  openHash();

  // 紙に出すときは、便利な機能を全部開く(閉じた物は紙に出ない)。動画は回さない。出した後で元に戻す
  var closed = [];
  addEventListener('beforeprint', function () {
    printing = true;
    closed = shelves.filter(function (d) { return !d.open; });
    videos.forEach(picture);
    closed.forEach(function (d) { d.open = true; });
  });
  addEventListener('afterprint', function () {
    closed.forEach(function (d) { d.open = false; }); closed = [];
    setTimeout(function () { printing = false; });
  });
  // 「戻る」で開き直した頁は、動画の状態だけが変わっていることがある
  addEventListener('pageshow', function () { videos.forEach(sync); });
})();
