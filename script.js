// COMPASS Browser — Sophisticated Frontend Logic
// All features wired: tabs, nav panels, history, address bar, status bar, clock

document.addEventListener('DOMContentLoaded', () => {

  /* ── DOM refs ────────────────────────────────────────────── */
  const sidebar      = document.getElementById('sidebar');
  const menuToggle   = document.getElementById('menuToggle');
  const tabBar       = document.getElementById('tabBar');
  const tabsCont     = document.getElementById('tabsContainer');
  const newTabBtn    = document.getElementById('newTabBtn');
  const addrInput    = document.getElementById('addrInput');
  const goBtn        = document.getElementById('goBtn');
  const backBtn      = document.getElementById('backBtn');
  const fwdBtn       = document.getElementById('fwdBtn');
  const reloadBtn    = document.getElementById('reloadBtn');
  const homeBtn      = document.getElementById('homeBtn');
  const homeView     = document.getElementById('homeView');
  const hwSearch     = document.getElementById('hwSearch');
  const hwSearchBtn  = document.getElementById('hwSearchBtn');
  const loadBar      = document.getElementById('loadBar');
  const statText     = document.getElementById('statText');
  const statTabCount = document.getElementById('statTabCount');
  const statClock    = document.getElementById('statClock');
  const historyBody  = document.getElementById('historyBody');
  const ambientEl    = document.querySelector('.ambient');

  /* ── State ───────────────────────────────────────────────── */
  const STORE_TABS    = 'compass_tabs_v3';
  const STORE_HIST    = 'compass_history_v1';
  let tabs            = [];
  let activeId        = null;
  let currentPanel    = null;
  let history_        = JSON.parse(localStorage.getItem(STORE_HIST) || '[]');
  const uid           = () => 't_' + Math.random().toString(36).slice(2, 9);
  const SEARCH_URL    = q => `https://duckduckgo.com/?q=${encodeURIComponent(q)}`;

  /* ── Clock ───────────────────────────────────────────────── */
  function updateClock() {
    const now = new Date();
    statClock.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }
  updateClock();
  setInterval(updateClock, 10000);

  /* ── Loading bar ─────────────────────────────────────────── */
  let loadTimer;
  function showLoad() {
    clearTimeout(loadTimer);
    loadBar.classList.remove('done');
    loadBar.classList.add('loading');
    loadTimer = setTimeout(() => {
      loadBar.classList.remove('loading');
      loadBar.classList.add('done');
      setTimeout(() => loadBar.classList.remove('done'), 600);
    }, 1200);
  }

  /* ── History ─────────────────────────────────────────────── */
  function addHistory(url, title) {
    const toggle = document.getElementById('saveHistoryToggle');
    if (toggle && !toggle.checked) return;
    const entry = { url, title: title || url, time: Date.now() };
    history_.unshift(entry);
    if (history_.length > 200) history_.pop();
    localStorage.setItem(STORE_HIST, JSON.stringify(history_));
    renderHistory();
  }

  function renderHistory() {
    if (!history_.length) {
      historyBody.innerHTML = `<div class="panel-empty">
        <div class="panel-empty-ic">◷</div>
        <div class="panel-empty-txt">No history yet</div></div>`;
      return;
    }
    historyBody.innerHTML = history_.slice(0, 80).map(h => {
      const d = new Date(h.time);
      const rel = formatRelTime(d);
      const host = (() => { try { return new URL(h.url).hostname; } catch { return h.url; } })();
      const fav = faviconFor(host);
      return `<div class="hist-item" data-url="${escHtml(h.url)}">
        <div class="hist-fav">${fav}</div>
        <div class="hist-info">
          <div class="hist-title">${escHtml(h.title)}</div>
          <div class="hist-url">${escHtml(host)}</div>
        </div>
        <div class="hist-time">${rel}</div>
      </div>`;
    }).join('');
    historyBody.querySelectorAll('.hist-item').forEach(el => {
      el.addEventListener('click', () => {
        openURL(el.dataset.url);
        closePanel();
      });
    });
  }

  function formatRelTime(d) {
    const diff = Date.now() - d.getTime();
    if (diff < 60000) return 'just now';
    if (diff < 3600000) return Math.floor(diff / 60000) + 'm ago';
    if (diff < 86400000) return Math.floor(diff / 3600000) + 'h ago';
    return d.toLocaleDateString();
  }

  function faviconFor(host) {
    const map = {
      'google.com': '🔍', 'github.com': '⌥', 'youtube.com': '▶',
      'reddit.com': '◈', 'duckduckgo.com': '🦆', 'wikipedia.org': '📖',
      'news.ycombinator.com': '◑', 'twitter.com': '𝕏', 'x.com': '𝕏',
    };
    for (const k in map) if (host.includes(k)) return map[k];
    return '🌐';
  }

  function escHtml(s) {
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }

  /* ── Tab System ──────────────────────────────────────────── */
  function createTab(url = '', activate = true) {
    const id = uid();
    const displayTitle = url ? ((() => { try { return new URL(url).hostname || 'New Tab'; } catch { return 'New Tab'; } })()) : 'New Tab';

    // Tab element
    const tabEl = document.createElement('div');
    tabEl.className = 'tab';
    tabEl.dataset.id = id;
    const fav = url ? faviconFor(new URL(url.startsWith('http') ? url : 'https://' + url).hostname) : '🌐';
    tabEl.innerHTML = `
      <span class="tab-fav">${fav}</span>
      <span class="tab-ttl">${escHtml(displayTitle)}</span>
      <button class="tab-x" title="Close">✕</button>`;
    tabBar.appendChild(tabEl);

    // iframe
    const frame = document.createElement('iframe');
    frame.className = 'tab-frame';
    frame.dataset.id = id;
    frame.src = url || 'newtab.html';
    tabsCont.appendChild(frame);

    // Tab click
    tabEl.addEventListener('click', e => {
      if (e.target.classList.contains('tab-x')) { closeTab(id); return; }
      setActive(id);
      closePanel();
    });

    // iframe load events
    frame.addEventListener('load', () => {
      try {
        const title = frame.contentDocument?.title || '';
        const src   = frame.src;
        const host  = (() => { try { return new URL(src).hostname; } catch { return ''; } })();
        const ttl   = title || host || 'Tab';
        tabEl.querySelector('.tab-fav').textContent = faviconFor(host);
        tabEl.querySelector('.tab-ttl').textContent = ttl;
        if (activeId === id) {
          addrInput.value = frame.src === 'newtab.html' || frame.src.includes('newtab.html') ? '' : frame.src;
          statText.textContent = host || 'Ready';
          addHistory(frame.src, ttl);
        }
        loadBar.classList.remove('loading');
        loadBar.classList.add('done');
        setTimeout(() => loadBar.classList.remove('done'), 600);
        updateNavBtns(frame);
      } catch {}
    });

    tabs.push({ id, url });
    if (activate) setActive(id);
    persist();
    return id;
  }

  function setActive(id) {
    activeId = id;
    closePanel();

    document.querySelectorAll('.tab').forEach(t =>
      t.classList.toggle('active', t.dataset.id === id));
    document.querySelectorAll('.tab-frame').forEach(f =>
      f.classList.toggle('active', f.dataset.id === id));

    homeView.classList.remove('vis');

    const frame = getFrame(id);
    if (frame) {
      try {
        addrInput.value = frame.src.includes('newtab.html') ? '' : frame.src;
        statText.textContent = (() => { try { return new URL(frame.src).hostname || 'Ready'; } catch { return 'Ready'; } })();
        updateNavBtns(frame);
      } catch {}
    }
    updateTabCount();

    // Update nav item
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  }

  function showHome() {
    activeId = null;
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-frame').forEach(f => f.classList.remove('active'));
    homeView.classList.add('vis');
    addrInput.value = '';
    statText.textContent = 'Home';
    backBtn.disabled = true;
    fwdBtn.disabled = true;
    updateTabCount();

    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.querySelector('[data-action="home"]')?.classList.add('active');
  }

  function closeTab(id) {
    const idx = tabs.findIndex(t => t.id === id);
    if (idx === -1) return;
    document.querySelector(`.tab[data-id="${id}"]`)?.remove();
    document.querySelector(`.tab-frame[data-id="${id}"]`)?.remove();
    tabs.splice(idx, 1);
    if (activeId === id) {
      if (tabs.length) setActive(tabs[Math.max(0, idx - 1)].id);
      else showHome();
    }
    persist();
    updateTabCount();
  }

  function getFrame(id) {
    return tabsCont.querySelector(`.tab-frame[data-id="${id}"]`);
  }

  function updateNavBtns(frame) {
    try {
      backBtn.disabled    = !frame.contentWindow?.history || frame.contentWindow.history.length <= 1;
      fwdBtn.disabled     = false; // can't detect reliably cross-origin
    } catch {
      backBtn.disabled = true;
      fwdBtn.disabled  = true;
    }
  }

  function updateTabCount() {
    statTabCount.textContent = tabs.length + (tabs.length === 1 ? ' tab' : ' tabs');
  }

  /* ── URL navigation ──────────────────────────────────────── */
  function toURL(raw) {
    raw = raw.trim();
    if (!raw) return null;
    if (raw.startsWith('http://') || raw.startsWith('https://')) return raw;
    if (/^[\w-]+\.[a-z]{2,}(\/.*)?$/.test(raw)) return 'https://' + raw;
    return SEARCH_URL(raw);
  }

  function openURL(raw) {
    const url = toURL(raw);
    if (!url) return;
    showLoad();
    if (!activeId) {
      createTab(url, true);
    } else {
      const frame = getFrame(activeId);
      if (frame) {
        frame.src = url;
        addrInput.value = url;
        const tabEl = tabBar.querySelector(`.tab[data-id="${activeId}"]`);
        try {
          const host = new URL(url).hostname;
          if (tabEl) {
            tabEl.querySelector('.tab-fav').textContent = faviconFor(host);
            tabEl.querySelector('.tab-ttl').textContent = host;
          }
          statText.textContent = host;
        } catch {}
        tabs.find(t => t.id === activeId).url = url;
        persist();
      }
    }
  }

  /* ── Panel system ────────────────────────────────────────── */
  const PANELS = {
    history:   'panelHistory',
    bookmarks: 'panelBookmarks',
    downloads: 'panelDownloads',
    chat:      'panelChat',
    tools:     'panelTools',
    settings:  'panelSettings',
  };

  function openPanel(name) {
    const panelId = PANELS[name];
    if (!panelId) return;

    // If same panel is open, close it
    if (currentPanel === name) { closePanel(); return; }

    // Hide all panels
    Object.values(PANELS).forEach(pid =>
      document.getElementById(pid)?.classList.remove('vis'));

    homeView.classList.remove('vis');
    document.querySelectorAll('.tab-frame').forEach(f => f.classList.remove('active'));

    document.getElementById(panelId)?.classList.add('vis');
    currentPanel = name;

    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.querySelector(`[data-action="${name}"]`)?.classList.add('active');

    if (name === 'history') renderHistory();
  }

  function closePanel() {
    if (!currentPanel) return;
    const panelId = PANELS[currentPanel];
    document.getElementById(panelId)?.classList.remove('vis');
    currentPanel = null;
    // Restore active tab or home
    if (activeId) {
      getFrame(activeId)?.classList.add('active');
    } else {
      homeView.classList.add('vis');
    }
  }

  /* ── Sidebar nav actions ─────────────────────────────────── */
  document.querySelectorAll('.nav-item').forEach(btn => {
    btn.addEventListener('click', () => {
      const action = btn.dataset.action;
      if (!action) return;

      switch (action) {
        case 'home':
          closePanel();
          showHome();
          break;
        case 'newtab':
          closePanel();
          createTab('newtab.html', true);
          break;
        case 'exit':
          if (confirm('Close COMPASS?')) window.close();
          break;
        case 'history':
        case 'bookmarks':
        case 'downloads':
        case 'chat':
        case 'tools':
        case 'settings':
          openPanel(action);
          break;
      }
    });
  });

  /* ── Top bar controls ────────────────────────────────────── */
  menuToggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });

  goBtn.addEventListener('click', () => {
    const raw = addrInput.value.trim();
    if (raw) { closePanel(); openURL(raw); }
  });

  addrInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') goBtn.click();
  });

  addrInput.addEventListener('focus', () => addrInput.select());

  newTabBtn.addEventListener('click', () => {
    closePanel();
    createTab('newtab.html', true);
  });

  homeBtn.addEventListener('click', () => {
    closePanel();
    showHome();
  });

  backBtn.addEventListener('click', () => {
    if (!activeId) return;
    try { getFrame(activeId)?.contentWindow?.history.back(); } catch {}
  });

  fwdBtn.addEventListener('click', () => {
    if (!activeId) return;
    try { getFrame(activeId)?.contentWindow?.history.forward(); } catch {}
  });

  reloadBtn.addEventListener('click', () => {
    if (!activeId) return;
    const frame = getFrame(activeId);
    if (frame) { showLoad(); frame.src = frame.src; }
  });

  /* ── Home search ─────────────────────────────────────────── */
  hwSearchBtn.addEventListener('click', () => {
    const q = hwSearch.value.trim();
    if (!q) return;
    createTab(SEARCH_URL(q), true);
  });
  hwSearch.addEventListener('keydown', e => {
    if (e.key === 'Enter') hwSearchBtn.click();
  });

  /* ── Shortcut clicks ─────────────────────────────────────── */
  document.querySelectorAll('.hw-shortcut').forEach(btn => {
    btn.addEventListener('click', () => {
      const url = btn.dataset.url;
      if (url) createTab(url, true);
    });
  });

  /* ── Ambient toggle ──────────────────────────────────────── */
  const toggleAmbient = document.getElementById('toggleAmbient');
  if (toggleAmbient) {
    toggleAmbient.addEventListener('change', () => {
      ambientEl.style.display = toggleAmbient.checked ? '' : 'none';
    });
  }

  /* ── Persistence ─────────────────────────────────────────── */
  function persist() {
    localStorage.setItem(STORE_TABS, JSON.stringify({ tabs, active: activeId }));
  }

  function restore() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORE_TABS) || 'null');
      if (saved?.tabs?.length) {
        saved.tabs.forEach(t => createTab(t.url || 'newtab.html', false));
        const target = saved.active && tabs.find(t => t.id === saved.active);
        if (target) setActive(target.id);
        else setActive(tabs[0].id);
        return;
      }
    } catch {}
    showHome();
  }

  /* ── Init ────────────────────────────────────────────────── */
  restore();
  updateTabCount();
  renderHistory();
});
