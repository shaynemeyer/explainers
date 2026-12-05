/* Search, browse filters and the light/dark toggle. Loaded by every page.
   The theme choice uses the same "theme" key as the books site, so it carries across both. */
(() => {
  const root = document.documentElement;
  const base = (document.querySelector('[data-root]') || {}).dataset?.root ?? '';

  /* ---------- theme ---------- */
  const mq = matchMedia('(prefers-color-scheme: dark)');
  const cur = () => root.dataset.theme || (mq.matches ? 'dark' : 'light');
  const label = () => (cur() === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
  document.querySelectorAll('.theme-toggle').forEach(b => {
    b.setAttribute('aria-label', label()); b.title = label();
    b.addEventListener('click', () => {
      const t = cur() === 'dark' ? 'light' : 'dark';
      root.dataset.theme = t;
      try { localStorage.setItem('theme', t); } catch (e) {}
      // Explainer pages draw Mermaid once with the theme of the moment, so redraw by reloading.
      if (b.hasAttribute('data-reload')) { location.reload(); return; }
      document.querySelectorAll('.theme-toggle').forEach(x => { x.setAttribute('aria-label', label()); x.title = label(); });
    });
  });

  /* ---------- search ---------- */
  let index = null, loading = null;
  const load = () => loading || (loading = fetch(base + 'search.json').then(r => r.json()).then(d => (index = d)).catch(() => (index = [])));
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = s => String(s).toLowerCase();

  function score(item, terms) {
    let total = 0;
    const title = norm(item.t), desc = norm(item.d), path = norm(item.p), tags = item.k.map(norm), heads = norm(item.h.join(' '));
    for (const t of terms) {
      let s = 0;
      if (title.startsWith(t)) s += 12; else if (title.includes(t)) s += 8;
      if (tags.some(k => k === t)) s += 7; else if (tags.some(k => k.includes(t))) s += 4;
      if (path.includes(t)) s += 4;
      if (desc.includes(t)) s += 3;
      if (heads.includes(t)) s += 2;
      if (!s) return 0; // every word must match somewhere
      total += s;
    }
    return total + (item.kind === 'topic' ? 1 : 0);
  }
  function hl(text, terms) {
    let out = esc(text);
    for (const t of terms) if (t.length > 1) out = out.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>');
    return out;
  }

  document.querySelectorAll('.xs').forEach(box => {
    const input = box.querySelector('input'), res = box.querySelector('.xs-res');
    if (!input || !res) return;
    let sel = -1;
    const close = () => { res.hidden = true; sel = -1; input.setAttribute('aria-expanded', 'false'); };
    const render = () => {
      const q = input.value.trim();
      if (!q) { close(); return; }
      const terms = norm(q).split(/\s+/).filter(Boolean);
      const hits = (index || []).map(it => [score(it, terms), it]).filter(h => h[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 8);
      res.innerHTML = (hits.length
        ? hits.map(([, it]) => `<a href="${base}${esc(it.s)}/"><small>${esc(it.p)}</small><b>${hl(it.t, terms)}</b><span>${hl(it.d, terms)}</span></a>`).join('')
        : `<p class="none">No matches for “${esc(q)}”.</p>`)
        + `<a class="all" href="${base}browse/?q=${encodeURIComponent(q)}">Filter all explainers by “${esc(q)}” →</a>`;
      res.hidden = false; sel = -1; input.setAttribute('aria-expanded', 'true');
    };
    input.addEventListener('focus', load);
    input.addEventListener('input', () => (index ? render() : load().then(render)));
    input.addEventListener('keydown', e => {
      const links = [...res.querySelectorAll('a')];
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!links.length) return;
        sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length;
        links.forEach((a, i) => a.setAttribute('aria-selected', i === sel));
        links[sel].scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter') {
        const target = links[sel >= 0 ? sel : 0];
        if (target) location.href = target.href;
      } else if (e.key === 'Escape') { close(); input.blur(); }
    });
    document.addEventListener('click', e => { if (!box.contains(e.target)) close(); });
  });

  // "/" focuses the first search box on the page.
  document.addEventListener('keydown', e => {
    if (e.key !== '/' || e.metaKey || e.ctrlKey || /input|textarea|select/i.test(document.activeElement?.tagName || '')) return;
    const first = document.querySelector('.hero .xs input') || document.querySelector('.xs input');
    if (first) { e.preventDefault(); first.focus(); }
  });

  /* ---------- contents sidebar (explainer pages) ---------- */
  const toc = document.getElementById('xtoc');
  if (toc) {
    // The top-bar button shows and hides the sidebar (wide screens) or opens and closes the drawer (narrow).
    // Its icon follows aria-expanded: a hamburger while closed, an X while open.
    const btn = document.querySelector('.xtoc-open'), closeBtn = toc.querySelector('.xtoc-close');
    const wide = matchMedia('(min-width: 1100px)');
    const isOpen = () => (wide.matches ? root.dataset.toc !== 'hidden' : toc.classList.contains('open'));
    const sync = () => {
      btn?.setAttribute('aria-expanded', String(isOpen()));
      btn?.setAttribute('aria-label', isOpen() ? 'Close contents' : 'Open contents');
    };
    const setHidden = v => {
      if (v) root.dataset.toc = 'hidden'; else delete root.dataset.toc;
      try { localStorage.setItem('toc', v ? 'hidden' : 'shown'); } catch (e) {}
      sync();
    };
    const setOpen = v => { toc.classList.toggle('open', v); sync(); };
    sync(); wide.addEventListener('change', () => { setOpen(false); sync(); });
    btn?.addEventListener('click', () => {
      if (wide.matches) setHidden(isOpen());
      else { setOpen(!isOpen()); if (isOpen()) closeBtn?.focus(); }
    });
    closeBtn?.addEventListener('click', () => { setOpen(false); btn?.focus(); });
    toc.addEventListener('click', e => { if (e.target.closest('a')) setOpen(false); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') setOpen(false); });

    // Highlight the first section that is in the reading zone near the top of the screen.
    const links = [...toc.querySelectorAll('ol a')];
    const visible = new Map();
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => visible.set(en.target.id, en.isIntersecting));
      const cur = links.find(a => visible.get(decodeURIComponent(a.hash.slice(1))));
      if (cur) links.forEach(a => (a === cur ? a.setAttribute('aria-current', 'location') : a.removeAttribute('aria-current')));
    }, { rootMargin: '-10% 0px -60% 0px' });
    links.forEach(a => { const el = document.getElementById(decodeURIComponent(a.hash.slice(1))); if (el) io.observe(el); });

    const top = document.querySelector('.xtop');
    if (top) {
      addEventListener('scroll', () => top.classList.toggle('show', scrollY > innerHeight), { passive: true });
      top.addEventListener('click', () => {
        history.pushState(null, '', location.pathname);
        const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
        scrollTo({ top: 0, behavior: still ? 'auto' : 'smooth' });
        toc.querySelector('.xtoc-title')?.focus();
      });
    }
  }

  /* ---------- width toggle (explainer pages) ---------- */
  document.querySelectorAll('.width-toggle').forEach(b => {
    const sync = () => {
      const wide = root.dataset.width === 'wide', l = wide ? 'Use standard layout' : 'Use wide layout';
      b.setAttribute('aria-label', l); b.title = l; b.setAttribute('aria-pressed', String(wide));
    };
    sync();
    b.addEventListener('click', () => {
      const wide = root.dataset.width !== 'wide';
      if (wide) root.dataset.width = 'wide'; else delete root.dataset.width;
      try { wide ? localStorage.setItem('width', 'wide') : localStorage.removeItem('width'); } catch (e) {}
      sync();
    });
  });

  /* ---------- browse filters ---------- */
  const list = document.getElementById('f-list');
  if (!list) return;
  const q = document.getElementById('f-q'), topic = document.getElementById('f-topic'), sort = document.getElementById('f-sort');
  const count = document.getElementById('f-count'), empty = document.getElementById('f-empty');
  const tagBtns = [...document.querySelectorAll('.tagf')];
  const cards = [...list.querySelectorAll('.xc')];
  const text = new Map(cards.map(c => [c, norm(c.textContent)]));

  const params = new URLSearchParams(location.search);
  q.value = params.get('q') || '';
  topic.value = params.get('topic') || '';
  sort.value = params.get('sort') || 'new';
  const want = new Set((params.get('tag') || '').split(',').filter(Boolean));
  tagBtns.forEach(b => b.setAttribute('aria-pressed', want.has(b.dataset.tag)));

  function apply(push) {
    const terms = norm(q.value).split(/\s+/).filter(Boolean);
    const tags = tagBtns.filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.tag);
    let shown = 0;
    for (const c of cards) {
      const ok = (!topic.value || c.dataset.cats.split(' ').includes(topic.value))
        && tags.every(t => c.dataset.tags.split(' ').includes(t))
        && terms.every(t => text.get(c).includes(t));
      c.hidden = !ok; if (ok) shown++;
    }
    const sorted = [...cards].sort((a, b) => sort.value === 'title'
      ? a.dataset.title.localeCompare(b.dataset.title)
      : b.dataset.date.localeCompare(a.dataset.date));
    sorted.forEach(c => list.appendChild(c));
    count.textContent = `${shown} of ${cards.length} explainers`;
    empty.hidden = shown > 0;
    if (push) {
      const p = new URLSearchParams();
      if (q.value.trim()) p.set('q', q.value.trim());
      if (topic.value) p.set('topic', topic.value);
      if (tags.length) p.set('tag', tags.join(','));
      if (sort.value !== 'new') p.set('sort', sort.value);
      history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : ''));
    }
  }
  q.addEventListener('input', () => apply(true));
  topic.addEventListener('change', () => apply(true));
  sort.addEventListener('change', () => apply(true));
  tagBtns.forEach(b => b.addEventListener('click', () => { b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true'); apply(true); }));
  document.getElementById('f-clear').addEventListener('click', () => {
    q.value = ''; topic.value = ''; sort.value = 'new'; tagBtns.forEach(b => b.setAttribute('aria-pressed', 'false')); apply(true);
  });
  apply(false);
})();
