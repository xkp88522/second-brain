(() => {
  const DATA = window.SECOND_BRAIN_DATA || {
    meta: { title: "第二大腦", subtitle: "", built_at: "", github_repo: "", inbox_label: "inbox" },
    domains: [],
    stats: { digests: 0, knowledge: 0, ideas: 0, external: 0, skills: 0 },
    digests: [],
    knowledge: [],
    ideas: [],
    external: [],
    skills: []
  };

  const state = {
    tab: "overview",
    query: "",
    domainFilters: [],
    credFilters: [],
    openDropdown: null,
    openItemId: null
  };

  const allItemsMap = new Map();
  ["digests", "knowledge", "ideas", "external", "skills"].forEach((key) => {
    (DATA[key] || []).forEach((it) => allItemsMap.set(it.id, it));
  });

  // DOM refs
  const $title = document.getElementById("siteTitle");
  const $builtAt = document.getElementById("builtAt");
  const $tabBar = document.getElementById("tabBar");
  const $filterBar = document.getElementById("filterBar");
  const $viewRoot = document.getElementById("viewRoot");
  const $searchInput = document.getElementById("searchInput");
  const $clearSearch = document.getElementById("clearSearch");
  const $submitLinkBtn = document.getElementById("submitLinkBtn");
  const $themeToggle = document.getElementById("themeToggle");
  const $themeIcon = document.getElementById("themeIcon");
  const $footerRepo = document.getElementById("footerRepo");
  const $brandHome = document.getElementById("brandHome");

  const $readerOverlay = document.getElementById("readerOverlay");
  const $closeReader = document.getElementById("closeReader");
  const $readerHeaderActions = document.getElementById("readerHeaderActions");
  const $readerMeta = document.getElementById("readerMeta");
  const $readerTitle = document.getElementById("readerTitle");
  const $readerTags = document.getElementById("readerTags");
  const $readerHtml = document.getElementById("readerHtml");

  const $guideModal = document.getElementById("guideModal");
  const $closeGuide = document.getElementById("closeGuide");

  // Theme handling
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    $themeIcon.textContent = theme === "dark" ? "☀️" : "🌙";
    try { localStorage.setItem("sb-theme", theme); } catch (_) {}
  }
  const savedTheme = (() => {
    try { return localStorage.getItem("sb-theme"); } catch (_) { return null; }
  })();
  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(savedTheme || (prefersDark ? "dark" : "light"));

  $themeToggle.addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme");
    applyTheme(cur === "dark" ? "light" : "dark");
  });

  // Header metadata
  $title.textContent = DATA.meta.title || "第二大腦";
  document.title = `${DATA.meta.title || "第二大腦"}｜知識庫與 github top10`;
  $builtAt.textContent = DATA.meta.built_at ? `更新於 ${DATA.meta.built_at}` : "本機知識庫";

  if (DATA.meta.github_repo) {
    $footerRepo.innerHTML = `<a href="https://github.com/${escapeHtml(DATA.meta.github_repo)}" target="_blank" rel="noopener noreferrer">GitHub: ${escapeHtml(DATA.meta.github_repo)}</a>`;
  } else {
    $footerRepo.textContent = "待綁定 GitHub Pages";
  }

  $submitLinkBtn.addEventListener("click", () => {
    if (DATA.meta.github_repo) {
      const label = encodeURIComponent(DATA.meta.inbox_label || "inbox");
      const title = encodeURIComponent("[投遞] ");
      const body = encodeURIComponent("文章連結：\n\n備註或想法：\n");
      const url = `https://github.com/${DATA.meta.github_repo}/issues/new?labels=${label}&title=${title}&body=${body}`;
      window.open(url, "_blank", "noopener,noreferrer");
    } else {
      $guideModal.classList.remove("hidden");
    }
  });
  $closeGuide.addEventListener("click", () => $guideModal.classList.add("hidden"));
  $guideModal.addEventListener("click", (e) => {
    if (e.target === $guideModal) $guideModal.classList.add("hidden");
  });

  $brandHome.addEventListener("click", () => {
    state.tab = "overview";
    state.query = "";
    $searchInput.value = "";
    $clearSearch.classList.add("hidden");
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  // Tabs
  const TABS = [
    { id: "overview", label: "總覽", count: null },
    { id: "digests", label: "github top10", count: DATA.stats.digests },
    { id: "knowledge", label: "知識庫", count: DATA.stats.knowledge },
    { id: "ideas", label: "靈感庫", count: DATA.stats.ideas },
    { id: "external", label: "外部工具", count: DATA.stats.external },
    { id: "skills", label: "已內化技能", count: DATA.stats.skills }
  ];

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function credBadge(cred) {
    if (!cred) return "";
    const c = cred.toUpperCase();
    const cls = ["S", "A", "B", "C", "D"].includes(c) ? `badge-cred-${c.toLowerCase()}` : "";
    return `<span class="badge ${cls}">可信度 ${escapeHtml(c)}</span>`;
  }

  function matchesQuery(item, q) {
    if (!q) return true;
    const hay = [
      item.title,
      item.summary,
      item.domain_label,
      item.category,
      item.status,
      (item.tags || []).join(" "),
      (item.html || "").replace(/<[^>]+>/g, " ")
    ]
      .join(" ")
      .toLowerCase();
    return q
      .toLowerCase()
      .split(/\s+/)
      .filter(Boolean)
      .every((term) => hay.includes(term));
  }

  function renderTabs() {
    $tabBar.innerHTML = TABS.map((t) => {
      const active = state.tab === t.id ? "active" : "";
      const cnt = t.count !== null ? `<span class="tab-count">${t.count}</span>` : "";
      return `<button type="button" class="tab-btn ${active}" data-tab="${t.id}">${t.label}${cnt}</button>`;
    }).join("");

    $tabBar.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.tab = btn.dataset.tab;
        render();
      });
    });
  }

  function buildMultiSelect({ id, allLabel, countUnit, options, selected }) {
    const isOpen = state.openDropdown === id;
    const hasSel = selected.length > 0;
    let triggerLabel = allLabel;
    if (selected.length === 1) {
      const found = options.find((o) => o.value === selected[0]);
      triggerLabel = found ? found.label : selected[0];
    } else if (selected.length > 1) {
      triggerLabel = `${countUnit} (${selected.length})`;
    }

    const itemsHtml = options
      .map((opt) => {
        const checked = selected.includes(opt.value);
        return `
          <button type="button" class="multi-select-option" data-ms-id="${id}" data-ms-val="${escapeHtml(opt.value)}" role="option" aria-selected="${checked}">
            <input type="checkbox" ${checked ? "checked" : ""} tabindex="-1" aria-hidden="true">
            <span>${escapeHtml(opt.label)}</span>
          </button>
        `;
      })
      .join("");

    return `
      <div class="multi-select" data-ms-wrap="${id}">
        <button type="button" class="multi-select-trigger ${hasSel ? "has-selection" : ""}" data-ms-toggle="${id}" aria-haspopup="listbox" aria-expanded="${isOpen}">
          <span>${escapeHtml(triggerLabel)}</span>
          <span class="multi-select-caret" aria-hidden="true">▾</span>
        </button>
        <div class="multi-select-menu ${isOpen ? "" : "hidden"}" role="listbox" aria-multiselectable="true">
          <button type="button" class="multi-select-option is-all" data-ms-id="${id}" data-ms-val="__all__">
            <input type="checkbox" ${!hasSel ? "checked" : ""} tabindex="-1" aria-hidden="true">
            <span>${escapeHtml(allLabel)}</span>
          </button>
          <div class="multi-select-divider"></div>
          ${itemsHtml}
        </div>
      </div>
    `;
  }

  function renderFilters() {
    if (state.tab !== "knowledge") {
      state.openDropdown = null;
      $filterBar.classList.add("hidden");
      $filterBar.innerHTML = "";
      return;
    }
    $filterBar.classList.remove("hidden");

    const domainOptions = DATA.domains.map((d) => ({ value: d.key, label: d.name }));
    const credOptions = ["S", "A", "B", "C", "D"].map((c) => ({ value: c, label: `可信度 ${c}` }));

    const domainDropdown = buildMultiSelect({
      id: "domain",
      allLabel: "全部領域",
      countUnit: "已選領域",
      options: domainOptions,
      selected: state.domainFilters
    });
    const credDropdown = buildMultiSelect({
      id: "cred",
      allLabel: "全部可信度",
      countUnit: "已選可信度",
      options: credOptions,
      selected: state.credFilters
    });
    const hasAnyFilter = state.domainFilters.length > 0 || state.credFilters.length > 0;
    const resetBtn = hasAnyFilter
      ? `<button type="button" class="filter-reset-btn" id="resetFiltersBtn">✕ 清除篩選</button>`
      : "";

    $filterBar.innerHTML = domainDropdown + credDropdown + resetBtn;

    $filterBar.querySelectorAll("[data-ms-toggle]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const id = btn.dataset.msToggle;
        state.openDropdown = state.openDropdown === id ? null : id;
        renderFilters();
      });
    });

    $filterBar.querySelectorAll("[data-ms-val]").forEach((opt) => {
      opt.addEventListener("click", (e) => {
        e.stopPropagation();
        const id = opt.dataset.msId;
        const val = opt.dataset.msVal;
        const targetArr = id === "domain" ? state.domainFilters : state.credFilters;
        if (val === "__all__") {
          targetArr.length = 0;
        } else {
          const idx = targetArr.indexOf(val);
          if (idx >= 0) targetArr.splice(idx, 1);
          else targetArr.push(val);
        }
        render();
      });
    });

    const $resetBtn = document.getElementById("resetFiltersBtn");
    if ($resetBtn) {
      $resetBtn.addEventListener("click", () => {
        state.domainFilters = [];
        state.credFilters = [];
        state.openDropdown = null;
        render();
      });
    }
  }

  function cardHtml(item) {
    let badges = "";
    if (item.section === "knowledge") {
      badges += `<span class="badge badge-domain">${escapeHtml(item.domain_label)}</span>`;
      badges += credBadge(item.credibility);
      if (item.practicality) badges += `<span class="badge">實用 ${escapeHtml(item.practicality)}</span>`;
    } else if (item.section === "ideas") {
      badges += `<span class="badge badge-domain">${escapeHtml(item.category)}</span>`;
      if (item.status) badges += `<span class="badge badge-cred-a">${escapeHtml(item.status)}</span>`;
    } else if (item.section === "external") {
      badges += `<span class="badge badge-domain">外部工具</span>`;
    } else if (item.section === "digests") {
      badges += `<span class="badge badge-domain">github top10</span>`;
    } else if (item.section === "skills") {
      badges += `<span class="badge badge-cred-s">${escapeHtml(item.kind)}</span>`;
    }

    const dateHtml = item.date ? `<span class="card-date">${escapeHtml(item.date)}</span>` : "";
    const tags = (item.tags || []).slice(0, 4).map((t) => `<span class="tag">#${escapeHtml(t)}</span>`).join("");

    return `
      <article class="card" data-id="${escapeHtml(item.id)}" tabindex="0" role="button">
        <div class="card-meta">${badges}${dateHtml}</div>
        <h3 class="card-title">${escapeHtml(item.title)}</h3>
        ${item.summary ? `<p class="card-summary">${escapeHtml(item.summary)}</p>` : ""}
        ${tags ? `<div class="tag-row">${tags}</div>` : ""}
      </article>
    `;
  }

  function bindCardClicks() {
    $viewRoot.querySelectorAll(".card[data-id]").forEach((el) => {
      const open = () => openReader(el.dataset.id);
      el.addEventListener("click", open);
      el.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          open();
        }
      });
    });
    $viewRoot.querySelectorAll("[data-goto-tab]").forEach((el) => {
      el.addEventListener("click", () => {
        state.tab = el.dataset.gotoTab;
        render();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });
  }

  function renderEmpty(title, desc) {
    return `<div class="empty-state"><div style="font-size:30px;">🗂️</div><h3>${escapeHtml(title)}</h3><p>${escapeHtml(desc)}</p></div>`;
  }

  function renderOverview() {
    const q = state.query.trim();
    if (q) {
      const matched = Array.from(allItemsMap.values()).filter((it) => matchesQuery(it, q));
      if (!matched.length) {
        return renderEmpty("找不到相符內容", `沒有包含「${q}」的筆記或簡報。`);
      }
      return `
        <div class="section-head"><h2>搜尋結果（${matched.length} 筆）</h2></div>
        <div class="cards-grid">${matched.map(cardHtml).join("")}</div>
      `;
    }

    let html = `
      <div class="stats-grid">
        <div class="stat-card" data-goto-tab="digests"><div class="stat-label">🔥 github top10</div><div class="stat-value">${DATA.stats.digests}</div></div>
        <div class="stat-card" data-goto-tab="knowledge"><div class="stat-label">🧠 查核知識</div><div class="stat-value">${DATA.stats.knowledge}</div></div>
        <div class="stat-card" data-goto-tab="ideas"><div class="stat-label">💡 靈感庫</div><div class="stat-value">${DATA.stats.ideas}</div></div>
        <div class="stat-card" data-goto-tab="external"><div class="stat-label">🧩 外部工具</div><div class="stat-value">${DATA.stats.external}</div></div>
        <div class="stat-card" data-goto-tab="skills"><div class="stat-label">⚡ 已內化技能</div><div class="stat-value">${DATA.stats.skills}</div></div>
      </div>
    `;

    if (DATA.digests.length) {
      const latest = DATA.digests[0];
      html += `
        <div class="section-head">
          <h2>🔥 最新 github top10（${escapeHtml(latest.date)}）</h2>
          <button type="button" class="section-link" data-goto-tab="digests">查看全部 →</button>
        </div>
        <div class="digest-hero markdown-body">${latest.html}</div>
      `;
    }

    const recentCombined = [...DATA.knowledge, ...DATA.ideas, ...DATA.external]
      .sort((a, b) => (b.date || "").localeCompare(a.date || ""))
      .slice(0, 6);

    html += `<div class="section-head"><h2>✨ 最新收錄與筆記</h2></div>`;
    if (recentCombined.length) {
      html += `<div class="cards-grid">${recentCombined.map(cardHtml).join("")}</div>`;
    } else {
      html += renderEmpty("尚無知識卡片", "執行一次每日收集或丟一則連結給第二大腦，內容就會出現在這裡。");
    }

    return html;
  }

  function renderSectionList(items, emptyTitle, emptyDesc) {
    const q = state.query.trim();
    let list = items.filter((it) => matchesQuery(it, q));
    if (state.tab === "knowledge") {
      if (state.domainFilters.length > 0) {
        list = list.filter((it) => state.domainFilters.includes(it.domain));
      }
      if (state.credFilters.length > 0) {
        list = list.filter((it) => state.credFilters.includes((it.credibility || "").toUpperCase()));
      }
    }
    if (!list.length) return renderEmpty(emptyTitle, emptyDesc);
    return `<div class="cards-grid">${list.map(cardHtml).join("")}</div>`;
  }

  function render() {
    renderTabs();
    renderFilters();
    let content = "";
    if (state.tab === "overview") {
      content = renderOverview();
    } else if (state.tab === "digests") {
      content = renderSectionList(DATA.digests, "尚未同步 github top10", "每日 09:00 自動同步或執行 sync_github_top10.py 後，內容會顯示於此。");
    } else if (state.tab === "knowledge") {
      content = renderSectionList(DATA.knowledge, "沒有符合條件的知識卡片", "可調整領域／可信度篩選，或開始收集新知。");
    } else if (state.tab === "ideas") {
      content = renderSectionList(DATA.ideas, "靈感庫目前為空", "所有存放於 04_Ideas/ 的靈感筆記都會自動顯示於此。");
    } else if (state.tab === "external") {
      content = renderSectionList(DATA.external, "尚無外部工具整理", "存放於 05_External_Designs/ 的工具評測與設計整理會顯示於此。");
    } else if (state.tab === "skills") {
      content = renderSectionList(DATA.skills, "尚無技能檔案", "高可信度且高實用性的知識精華會內化為標準技能並顯示於此。");
    }
    $viewRoot.innerHTML = content;
    bindCardClicks();
  }

  // Reader Sheet
  function openReader(id, pushHash = true) {
    const item = allItemsMap.get(id);
    if (!item) return;
    state.openItemId = id;

    let metaHtml = "";
    if (item.domain_label) metaHtml += `<span class="badge badge-domain">${escapeHtml(item.domain_label)}</span>`;
    if (item.category) metaHtml += `<span class="badge badge-domain">${escapeHtml(item.category)}</span>`;
    if (item.status) metaHtml += `<span class="badge badge-cred-a">${escapeHtml(item.status)}</span>`;
    if (item.credibility) metaHtml += credBadge(item.credibility);
    if (item.practicality) metaHtml += `<span class="badge">實用度 ${escapeHtml(item.practicality)}</span>`;
    if (item.kind) metaHtml += `<span class="badge badge-cred-s">${escapeHtml(item.kind)}</span>`;
    if (item.date) metaHtml += `<span>📅 ${escapeHtml(item.date)}</span>`;
    if (item.path) metaHtml += `<span>📄 ${escapeHtml(item.path)}</span>`;

    $readerMeta.innerHTML = metaHtml;
    $readerTitle.textContent = item.title;
    $readerTags.innerHTML = (item.tags || []).map((t) => `<span class="tag">#${escapeHtml(t)}</span>`).join("");
    $readerHtml.innerHTML = item.html || "<p>（無內文）</p>";

    let actions = "";
    if (item.source_url && /^https?:\/\//.test(item.source_url)) {
      actions += `<a class="btn btn-primary" href="${escapeHtml(item.source_url)}" target="_blank" rel="noopener noreferrer">原文連結 ↗</a>`;
    }
    $readerHeaderActions.innerHTML = actions;

    $readerOverlay.classList.remove("hidden");
    document.body.style.overflow = "hidden";
    if (pushHash) {
      history.replaceState(null, "", `#item=${encodeURIComponent(id)}`);
    }
  }

  function closeReader(clearHash = true) {
    state.openItemId = null;
    $readerOverlay.classList.add("hidden");
    document.body.style.overflow = "";
    if (clearHash && location.hash.startsWith("#item=")) {
      history.replaceState(null, "", location.pathname + location.search);
    }
  }

  $closeReader.addEventListener("click", () => closeReader(true));
  $readerOverlay.addEventListener("click", (e) => {
    if (e.target === $readerOverlay) closeReader(true);
  });

  // Close filter dropdown on outside click
  document.addEventListener("click", (e) => {
    if (state.openDropdown && !$filterBar.contains(e.target)) {
      state.openDropdown = null;
      renderFilters();
    }
  });

  // Keyboard shortcuts
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (state.openDropdown) {
        state.openDropdown = null;
        renderFilters();
      }
      if (!$readerOverlay.classList.contains("hidden")) closeReader(true);
      if (!$guideModal.classList.contains("hidden")) $guideModal.classList.add("hidden");
    } else if (e.key === "/" && document.activeElement !== $searchInput) {
      e.preventDefault();
      $searchInput.focus();
    }
  });

  // Search
  $searchInput.addEventListener("input", () => {
    state.query = $searchInput.value;
    $clearSearch.classList.toggle("hidden", !state.query);
    render();
  });
  $clearSearch.addEventListener("click", () => {
    state.query = "";
    $searchInput.value = "";
    $clearSearch.classList.add("hidden");
    render();
    $searchInput.focus();
  });

  // Initial render + deep link
  render();
  if (location.hash.startsWith("#item=")) {
    const targetId = decodeURIComponent(location.hash.slice("#item=".length));
    if (allItemsMap.has(targetId)) openReader(targetId, false);
  }
})();
