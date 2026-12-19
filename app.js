(() => {
  const state = {
    items: [],
    meta: null,
    activeSource: 'ALL',
    query: '',
  };

  const els = {
    lastUpdated: document.getElementById('lastUpdated'),
    totalCount: document.getElementById('totalCount'),
    sourceCount: document.getElementById('sourceCount'),
    agentMode: document.getElementById('agentMode'),
    digestCard: document.getElementById('digestCard'),
    digestTime: document.getElementById('digestTime'),
    digestText: document.getElementById('digestText'),
    digestTopics: document.getElementById('digestTopics'),
    sourceFilters: document.getElementById('sourceFilters'),
    searchInput: document.getElementById('searchInput'),
    newsFeed: document.getElementById('newsFeed'),
    refreshBtn: document.getElementById('refreshBtn'),
    themeBtn: document.getElementById('themeBtn'),
  };

  function escapeHtml(value) {
    return String(value ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function safeUrl(url) {
    try {
      const parsed = new URL(url, window.location.href);
      return parsed.protocol === 'https:' || parsed.protocol === 'http:' ? parsed.href : '#';
    } catch {
      return '#';
    }
  }

  function initTheme() {
    const saved = localStorage.getItem('hk-news-theme');
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    applyTheme(saved || (prefersDark ? 'dark' : 'light'));
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    els.themeBtn.textContent = theme === 'dark' ? '☀' : '☾';
    localStorage.setItem('hk-news-theme', theme);
  }

  function normalizePayload(raw) {
    if (Array.isArray(raw)) {
      return {
        updated_at: raw[0]?.date || '—',
        summarizer: 'Antigravity Remote Agent',
        digest: '',
        topics: [],
        items: raw,
      };
    }
    return {
      updated_at: raw.updated_at || raw.items?.[0]?.date || '—',
      summarizer: raw.summarizer || 'Antigravity Remote Agent',
      digest: raw.digest || '',
      topics: Array.isArray(raw.topics) ? raw.topics : [],
      items: Array.isArray(raw.items) ? raw.items : [],
    };
  }

  function renderStatus() {
    const uniqueSources = new Set(state.items.map((item) => item.source).filter(Boolean));
    els.lastUpdated.textContent = state.meta?.updated_at || '—';
    els.totalCount.textContent = `${state.items.length} 則`;
    els.sourceCount.textContent = `${uniqueSources.size} 個`;
    els.agentMode.textContent = state.meta?.summarizer || 'Antigravity Remote Agent';

    if (state.meta?.digest) {
      els.digestCard.hidden = false;
      els.digestTime.textContent = state.meta.updated_at ? `HKT ${state.meta.updated_at}` : '';
      els.digestText.textContent = state.meta.digest;
      els.digestTopics.innerHTML = (state.meta.topics || [])
        .map((topic) => `<span class="topic-tag"># ${escapeHtml(topic)}</span>`)
        .join('');
    } else {
      els.digestCard.hidden = true;
    }
  }

  function renderFilters() {
    const counts = new Map();
    for (const item of state.items) {
      const src = item.source || '其他';
      counts.set(src, (counts.get(src) || 0) + 1);
    }

    const pills = [
      { key: 'ALL', label: `全部 (${state.items.length})` },
      ...[...counts.entries()]
        .sort((a, b) => b[1] - a[1])
        .map(([src, count]) => ({ key: src, label: `${src} (${count})` })),
    ];

    els.sourceFilters.innerHTML = pills
      .map(
        (pill) => `
          <button
            type="button"
            class="pill ${state.activeSource === pill.key ? 'active' : ''}"
            data-source="${escapeHtml(pill.key)}"
          >${escapeHtml(pill.label)}</button>
        `,
      )
      .join('');

    els.sourceFilters.querySelectorAll('.pill').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.activeSource = btn.dataset.source || 'ALL';
        renderFilters();
        renderFeed();
      });
    });
  }

  function renderFeed() {
    const q = state.query.trim().toLowerCase();
    const filtered = state.items.filter((item) => {
      if (state.activeSource !== 'ALL' && (item.source || '其他') !== state.activeSource) {
        return false;
      }
      if (!q) return true;
      const haystack = `${item.title || ''} ${item.summary || ''} ${item.source || ''} ${item.category || ''}`.toLowerCase();
      return haystack.includes(q);
    });

    if (!filtered.length) {
      els.newsFeed.innerHTML = '<div class="empty-state">找不到符合條件的新聞。</div>';
      return;
    }

    els.newsFeed.innerHTML = filtered
      .map((item) => {
        const href = escapeHtml(safeUrl(item.url));
        const category = item.category
          ? `<span class="category-badge">${escapeHtml(item.category)}</span>`
          : '';
        return `
          <article class="news-card">
            <div class="card-meta">
              <span class="source-badge">${escapeHtml(item.source || '新聞來源')}</span>
              ${category}
              <time datetime="${escapeHtml(item.date || '')}">${escapeHtml(item.date || '')}</time>
            </div>
            <h2>
              <a href="${href}" target="_blank" rel="noopener noreferrer">${escapeHtml(item.title)}</a>
            </h2>
            <p>${escapeHtml(item.summary)}</p>
            <div class="card-footer">
              <a class="read-more" href="${href}" target="_blank" rel="noopener noreferrer">閱讀原文 →</a>
            </div>
          </article>
        `;
      })
      .join('');
  }

  async function loadNews() {
    els.newsFeed.innerHTML = '<div class="loading-state">正在載入全球科技與財經即時新聞...</div>';
    try {
      const res = await fetch(`news.json?t=${Date.now()}`, { cache: 'no-store' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const raw = await res.json();
      const normalized = normalizePayload(raw);
      state.meta = normalized;
      state.items = [...normalized.items].sort((a, b) =>
        String(b.date || '').localeCompare(String(a.date || '')),
      );
      if (state.activeSource !== 'ALL' && !state.items.some((i) => i.source === state.activeSource)) {
        state.activeSource = 'ALL';
      }
      renderStatus();
      renderFilters();
      renderFeed();
    } catch (err) {
      els.newsFeed.innerHTML = `<div class="error-state">載入失敗：${escapeHtml(err.message)}。請稍後再試。</div>`;
    }
  }

  els.searchInput.addEventListener('input', (e) => {
    state.query = e.target.value;
    renderFeed();
  });

  els.refreshBtn.addEventListener('click', loadNews);

  els.themeBtn.addEventListener('click', () => {
    const current = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    applyTheme(current === 'dark' ? 'light' : 'dark');
  });

  initTheme();
  loadNews();
  setInterval(loadNews, 15 * 60 * 1000);
})();
