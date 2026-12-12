// 단계 넘기기 도식(.stepper). 마크업과 규칙은 .claude/skills/_shared/image/IMAGE_STYLE.md
(function () {
  document
    .querySelectorAll('.stepper:not([data-ready])')
    .forEach(function (el) {
      el.dataset.ready = '1';
      var last = +el.dataset.last,
        ms = +(el.dataset.ms || 2000);
      var view = document.createElement('div'),
        ctrl = document.createElement('div');
      view.className = 'stepper-view';
      ctrl.className = 'stepper-ctrl';
      ctrl.innerHTML =
        '<button type="button" class="prev" aria-label="이전 단계"></button>' +
        '<button type="button" class="first" aria-label="처음으로"></button>' +
        '<button type="button" class="play" aria-label="재생"></button>' +
        '<button type="button" class="next" aria-label="다음 단계"></button>';
      el.appendChild(view);
      el.appendChild(ctrl);
      var prev = ctrl.querySelector('.prev'),
        first = ctrl.querySelector('.first'),
        next = ctrl.querySelector('.next'),
        play = ctrl.querySelector('.play');
      var imgs = { light: [], dark: [] },
        cur = 0,
        timer = null;
      Object.keys(imgs).forEach(function (m) {
        for (var i = 0; i <= last; i++) {
          var im = new Image();
          im.src = el.dataset.src.replace('{i}', i).replace('{mode}', m);
          im.alt = el.dataset.alt;
          im.className = m;
          imgs[m].push(im);
        }
      });
      var ico = {
        prev: '<path d="M15.4 5.4 14 4l-8 8 8 8 1.4-1.4L8.8 12z"/>',
        next: '<path d="M8.6 5.4 10 4l8 8-8 8-1.4-1.4L15.2 12z"/>',
        play: '<path d="M8 5v14l11-7z"/>',
        pause: '<path d="M6 5h4v14H6zM14 5h4v14h-4z"/>',
        again:
          '<path d="M12 4a8 8 0 1 0 8 8h-2.4A5.6 5.6 0 1 1 12 6.4V10l5-4.5L12 1z"/>',
      };
      function icon(btn, k) {
        btn.innerHTML =
          '<svg viewBox="0 0 24 24" aria-hidden="true">' + ico[k] + '</svg>';
      }
      function label() {
        var k = timer ? 'pause' : 'play';
        icon(play, k);
        play.setAttribute(
          'aria-label',
          timer ? '정지' : cur === last ? '다시 재생' : '재생',
        );
      }
      icon(prev, 'prev');
      icon(first, 'again');
      icon(next, 'next');
      function show(k) {
        cur = Math.max(0, Math.min(last, k));
        view.textContent = '';
        view.appendChild(imgs.light[cur]);
        view.appendChild(imgs.dark[cur]);
        prev.disabled = first.disabled = cur === 0;
        next.disabled = cur === last;
        label();
      }
      function stop() {
        clearInterval(timer);
        timer = null;
        label();
      }
      function start() {
        if (cur === last) show(0);
        timer = setInterval(function () {
          show(cur + 1);
          if (cur === last) stop();
        }, ms);
        label();
      }
      prev.addEventListener('click', function () {
        stop();
        show(cur - 1);
      });
      first.addEventListener('click', function () {
        stop();
        show(0);
      });
      next.addEventListener('click', function () {
        stop();
        show(cur + 1);
      });
      play.addEventListener('click', function () {
        if (timer) stop();
        else start();
      });
      show(0);
      var still =
        window.matchMedia &&
        matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (!still && 'IntersectionObserver' in window) {
        var io = new IntersectionObserver(
          function (es) {
            if (es[0].isIntersecting) {
              io.disconnect();
              start();
            }
          },
          { threshold: 0.6 },
        );
        io.observe(el);
      }
    });
})();
