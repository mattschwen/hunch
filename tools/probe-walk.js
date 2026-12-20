// The last part of the probe (tools/probe.html): the change from one page of the site to the next.
// tools/probe.mjs adds this file to each page of the site it serves.  It does nothing until the
// test page has finished and left its report in this window's session storage; then this window
// walks the route there by the site's own links, as a reader would, and on each page this notes
// what the browser did: whether the page came up as a view transition, and whether that ran to its
// end.  On the last page the result is added to the report, and the report is sent.
(function () {
  var raw = null, state, hop, t0 = performance.now();
  try { raw = sessionStorage.getItem('hunch-probe'); } catch (e) { return; }
  if (!raw || window.top !== window) { return; }
  state = JSON.parse(raw);
  hop = { page: location.pathname, flowed: 0 };
  addEventListener('pagereveal', function (e) {
    hop.reveal = 1;
    if (!e.viewTransition) { return; }
    hop.flowed = 1;
    e.viewTransition.ready.then(function () { hop.ready = 1; }, function (err) { hop.ready = 0; hop.why = String(err && err.message || err); });
    e.viewTransition.finished.then(function () { hop.finished = Math.round(performance.now() - t0); }, function () { hop.finished = -1; });
  });
  addEventListener('error', function (e) { hop.error = e.message || e.type; });
  document.addEventListener('visibilitychange', function () { if (document.hidden) { hop.hidden = 1; } });

  function rules(list) {                    // how many times this page asks for the transition (@view-transition)
    var n = 0, i;
    for (i = 0; i < list.length; i++) {
      if (/^@view-transition/.test(list[i].cssText)) { n++; }
      if (list[i].cssRules) { n += rules(list[i].cssRules); }
    }
    return n;
  }
  function finish() {
    var hops = state.hops, links = hops.slice(1), can = 'CSSViewTransitionRule' in window && hops.some(function (h) { return h.reveal; });
    var arrived = hops.map(function (h) { return h.page.replace(/^\//, ''); }).join(' > ');
    var errors = hops.filter(function (h) { return h.error; }).map(function (h) { return h.page + ': ' + h.error; });
    var hidden = hops.some(function (h) { return h.hidden; }) || state.hidden;
    var lame = links.filter(function (h) { return !(h.flowed === 1 && h.ready !== 0 && h.finished > 0 && h.asks > 0 && h.named === 1); });
    var ok, detail;
    if (!can) {
      ok = !errors.length && !links.some(function (h) { return h.noLink; });
      detail = 'this browser does not change pages as a view transition: they change at once (' + arrived + ')';
    } else if (state.less) {
      ok = !errors.length && !links.some(function (h) { return h.flowed; });
      detail = 'less motion is asked for on this machine: the pages change at once (' + arrived + ')';
    } else {
      ok = !errors.length && lame.length === 0;
      detail = lame.length ? lame.map(function (h) { return h.page + ': ' + JSON.stringify(h); }).join('; ')
        : links.length + ' changes of page by the site\'s links (' + arrived + '), each a view transition run to its end, the name in the head the one thing named';
    }
    if (errors.length) { detail = 'a page threw: ' + errors.join('; ') + '; ' + detail; }
    if (hidden) { detail += ' [the window had been hidden]'; }
    state.report.results.push({ name: 'from one page of the site to the next the old page thins away as the new one comes up, where the browser can', ok: ok, detail: detail });
    state.report.walk = hops;
    try { sessionStorage.removeItem('hunch-probe'); } catch (e) { /* nothing to do */ }
    fetch('/report', { method: 'POST', body: JSON.stringify(state.report) }).then(function () {
      var bad = state.report.results.filter(function (r) { return !r.ok; }).length, note = document.createElement('p');
      note.textContent = 'The probe is done: ' + bad + ' failed of ' + state.report.results.length + '. This tab can be closed.';
      note.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:99999;margin:0;padding:12px 16px;background:#111;color:#fff;font:14px/1.4 system-ui,sans-serif';
      document.body.appendChild(note);
    });
  }
  addEventListener('load', function () {
    setTimeout(function () {
      var next, link, all = document.querySelectorAll('body *'), i;
      hop.asks = 0; hop.named = 0;
      try { for (i = 0; i < document.styleSheets.length; i++) { hop.asks += rules(document.styleSheets[i].cssRules); } } catch (e) { hop.asks = -1; }
      for (i = 0; i < all.length; i++) { if (getComputedStyle(all[i]).viewTransitionName === 'hunch-name') { hop.named++; } }
      state.hops.push(hop);
      next = state.route.shift();
      if (next === undefined) { finish(); return; }
      link = document.querySelector('a[href="' + next + '"]');
      if (!link) { hop.noLink = 1; }
      sessionStorage.setItem('hunch-probe', JSON.stringify(state));
      if (link) { link.click(); } else { location.href = '/' + next; }
    }, 1800);
  });
})();
