// FVのCTAボタンを通り過ぎたら、画面下の追従CTAを表示する
(function () {
  var fixed = document.getElementById('icl-fixed');
  var fvCta = document.querySelector('.icl-fv__cta');
  if (!fixed) return;
  if (!fvCta) { fixed.classList.add('is-show'); return; }

  var ticking = false;
  function update() {
    ticking = false;
    fixed.classList.toggle('is-show', fvCta.getBoundingClientRect().bottom < 0);
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
  }, { passive: true });
  update();
})();

// 動画：サムネイルを押すと、ページの中で再生する（押すまでYouTubeは読み込まない）
(function () {
  document.querySelectorAll('.icl-about__video-link').forEach(function (link) {
    link.addEventListener('click', function (e) {
      if (link.dataset.fallback || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      var frame = document.createElement('iframe');
      frame.src = 'https://www.youtube-nocookie.com/embed/' + link.dataset.videoId + '?autoplay=1&rel=0&playsinline=1&hl=ja';
      frame.title = link.dataset.videoTitle;
      frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      frame.allowFullscreen = true;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      // 埋め込みが許可されていない環境では、サムネイルに戻してYouTubeを開く
      document.addEventListener('securitypolicyviolation', function (v) {
        if (link.dataset.fallback || !/^(frame|child|default)-src/.test(v.effectiveDirective || v.violatedDirective)) return;
        link.dataset.fallback = '1';
        frame.replaceWith(link);
        window.open(link.href, '_blank', 'noopener');
      });
      link.replaceWith(frame);
      frame.focus();
    });
  });
})();
