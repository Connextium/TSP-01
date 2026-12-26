(() => {
  const layout = document.querySelector('[data-report-pdf]');
  if (!layout) return;
  const header = document.querySelector('.site-header');
  const links = [...document.querySelectorAll('.forum-toc-link')];
  const sections = [...document.querySelectorAll('.forum-section')];
  const views = [...document.querySelectorAll('[data-view]')];
  const reading = document.getElementById('reading-view');
  const pdf = document.getElementById('pdf-view');
  const frame = pdf.querySelector('iframe');
  const contents = document.getElementById('report-contents');
  const toggle = document.querySelector('.forum-toc-toggle');
  const mobile = window.matchMedia('(max-width: 900px)');
  let mode = 'reading';
  let current = links.find(a => a.hash === location.hash) || links[0];
  let scheduled = false;

  function setCurrent(link) {
    current = link;
    links.forEach(a => {
      if (a === link) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
  }
  function loadPdf(link = current) {
    const pageMode = layout.dataset.pdfPageMode === 'none' ? '&pagemode=none' : '';
    // A new document URL makes embedded PDF viewers apply the page fragment reliably.
    const separator = layout.dataset.reportPdf.includes('?') ? '&' : '?';
    const src = `${layout.dataset.reportPdf}${separator}readerPage=${link.dataset.page}#page=${link.dataset.page}&view=FitH${pageMode}`;
    if (frame.getAttribute('src') !== src) frame.src = src;
    const openLink = pdf.querySelector('[data-pdf-open]');
    if (openLink) openLink.href = src;
  }
  function setView(next) {
    const selected = links.find(link => link.hash === location.hash);
    if (selected) setCurrent(selected);
    mode = next;
    reading.hidden = next !== 'reading';
    pdf.hidden = next !== 'pdf';
    views.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.view === next)));
    if (next === 'pdf') loadPdf();
    else if (location.hash) document.querySelector(current.hash)?.scrollIntoView({block: 'start'});
  }
  function setContents(open) {
    contents.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? 'Hide contents' : 'Show contents';
  }
  function updateViewport() {
    layout.style.setProperty('--forum-header-offset', `${Math.ceil(header.getBoundingClientRect().height) + 18}px`);
    setContents(!mobile.matches);
  }
  links.forEach(link => link.addEventListener('click', event => {
    setCurrent(link);
    if (mode === 'pdf') {
      event.preventDefault();
      history.pushState(null, '', link.hash);
      loadPdf(link);
      pdf.scrollIntoView({block: 'start'});
    }
    if (mobile.matches) setContents(false);
  }));
  views.forEach(button => button.addEventListener('click', () => setView(button.dataset.view)));
  document.querySelectorAll('[data-open-pdf]').forEach(button => button.addEventListener('click', event => {
    const link = links.find(item => item.dataset.page === button.dataset.openPdf);
    if (!link) return;
    event.preventDefault();
    history.pushState(null, '', link.hash);
    setCurrent(link);
    setView('pdf');
    pdf.scrollIntoView({block: 'start'});
    if (mobile.matches) setContents(false);
  }));
  toggle.addEventListener('click', () => setContents(contents.hidden));
  window.addEventListener('resize', updateViewport);
  window.addEventListener('hashchange', () => {
    const link = links.find(a => a.hash === location.hash);
    if (!link) return;
    setCurrent(link);
    if (mode === 'pdf') loadPdf(link);
  });
  window.addEventListener('popstate', () => {
    const link = links.find(a => a.hash === location.hash) || links[0];
    setCurrent(link);
    if (mode === 'pdf') loadPdf(link);
  });
  window.addEventListener('scroll', () => {
    if (scheduled || mode !== 'reading') return;
    scheduled = true;
    requestAnimationFrame(() => {
      let active = sections[0];
      const boundary = header.getBoundingClientRect().height + 70;
      for (const section of sections) {
        if (section.getBoundingClientRect().top <= boundary) active = section;
        else break;
      }
      const link = links.find(a => a.hash === `#${active.id}`);
      if (link) setCurrent(link);
      scheduled = false;
    });
  }, {passive: true});
  updateViewport();
  setCurrent(current);
  if (layout.dataset.initialView === 'pdf') setView('pdf');
  window.addEventListener('load', () => {
    const initial = links.find(link => link.hash === location.hash);
    if (initial) {
      if (mode === 'pdf') {
        loadPdf(initial);
        pdf.scrollIntoView({block: 'start'});
      } else document.querySelector(initial.hash)?.scrollIntoView({block: 'start'});
      setCurrent(initial);
    }
  }, {once: true});
})();
