/* ==========================================================================
 * Dark Skill Forge — Specification Portal Controller
 * Smooth Filter Transitions · Horizontal/Vertical Sliding Gliders · Cross-Fade
 * ========================================================================== */

import {
  GLYPHS,
  PRESETS,
  REPO_URL,
  ROUTES,
  SKILLS,
  TARGETS,
  buildInstallCommands,
  copyToClipboard,
  initThemeControl,
  wireKeyboardTabs
} from './data.js';

const TOAST_ID = 'spec-toast';

const state = {
  winTab: 'install',
  heroPreset: 'all',
  route: 'simple',
  filter: 'all',
  activeSlug: 'focus-compass',
  selected: new Set(PRESETS.all),
  targetId: 'agents',
  osMode: 'script',
  ready: false
};

const gliderUpdaters = [];

function withLineNumbers(html) {
  return html
    .split('\n')
    .map((line, i) => `<span class="code-line"><span class="ln">${i + 1}</span>${line}</span>`)
    .join('\n');
}

function replayAnim(el, className) {
  if (!el || !state.ready) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  el.classList.remove(className);
  void el.offsetWidth;
  el.classList.add(className);
}

/* ==========================================================================
 * Sliding Glider Helpers (Horizontal Tabs & Vertical Active Rail)
 * ========================================================================== */
function attachHorizontalGlider(containerSelector, gliderSelector, itemSelector) {
  const host = document.querySelector(containerSelector);
  if (!host) return () => {};
  const glider = host.querySelector(gliderSelector);
  if (!glider) return () => {};

  const update = () => {
    const active = host.querySelector(`${itemSelector}[aria-selected="true"]`);
    if (!active) return;
    glider.style.width = `${active.offsetWidth}px`;
    glider.style.transform = `translateX(${active.offsetLeft}px)`;
  };

  update();
  requestAnimationFrame(() => {
    glider.dataset.ready = 'true';
  });

  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(update);
    ro.observe(host);
    host.querySelectorAll(itemSelector).forEach((el) => ro.observe(el));
  }
  gliderUpdaters.push(update);
  return update;
}

function createVerticalSlider(containerId, sliderId, activeSelector) {
  const host = document.getElementById(containerId);
  const slider = document.getElementById(sliderId);
  if (!host || !slider) return () => {};

  const update = () => {
    const active = host.querySelector(activeSelector);
    if (!active) {
      slider.style.opacity = '0';
      return;
    }
    const hostRect = host.getBoundingClientRect();
    const actRect = active.getBoundingClientRect();
    const top = actRect.top - hostRect.top;
    slider.style.opacity = '1';
    slider.style.height = `${actRect.height}px`;
    slider.style.transform = `translateY(${top}px)`;
  };

  update();
  requestAnimationFrame(() => {
    slider.dataset.ready = 'true';
  });

  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(update);
    ro.observe(host);
  }
  gliderUpdaters.push(update);
  return update;
}

let updateHeroGlider = () => {};
let updateFilterGlider = () => {};
let updateOsGlider = () => {};
let updateScenarioSlider = () => {};
let updateSpecSlider = () => {};

/* ==========================================================================
 * Topbar Scroll Progress Rail
 * ========================================================================== */
function initNavScrollSpy() {
  const nav = document.getElementById('header-nav');
  if (!nav) return;

  const links = Array.from(nav.querySelectorAll('.nav-item[data-section]'));
  const sections = links
    .map((link) => ({ id: link.dataset.section, link, el: document.getElementById(link.dataset.section) }))
    .filter((entry) => entry.el);

  let activeId = null;

  const setActive = (id) => {
    if (activeId === id) return;
    activeId = id;
    links.forEach((link) => {
      if (link.dataset.section === id) {
        link.setAttribute('aria-current', 'location');
      } else {
        link.removeAttribute('aria-current');
      }
    });
  };

  const detectSection = () => {
    const root = document.documentElement;
    const atBottom = window.scrollY + window.innerHeight >= root.scrollHeight - 24;
    if (atBottom && sections.length > 0) {
      setActive(sections[sections.length - 1].id);
      return;
    }

    const triggerLine = 140;
    let current = null;
    for (const s of sections) {
      if (s.el.getBoundingClientRect().top <= triggerLine) {
        current = s.id;
      }
    }
    setActive(current);
  };

  links.forEach((link) => {
    link.addEventListener('click', () => setActive(link.dataset.section));
  });

  let ticking = false;
  window.addEventListener('scroll', () => {
    if (!ticking) {
      ticking = true;
      requestAnimationFrame(() => {
        ticking = false;
        detectSection();
      });
    }
  }, { passive: true });

  detectSection();
}

function initScrollRail() {
  const root = document.documentElement;
  let ticking = false;
  const update = () => {
    ticking = false;
    const max = Math.max(1, root.scrollHeight - window.innerHeight);
    const ratio = Math.min(1, Math.max(0, window.scrollY / max));
    root.style.setProperty('--scroll-progress', ratio.toFixed(4));
  };
  update();
  window.addEventListener('scroll', () => {
    if (!ticking) {
      ticking = true;
      requestAnimationFrame(update);
    }
  }, { passive: true });
}

/* ==========================================================================
 * Hero Dual-Tab Preview
 * ========================================================================== */
function renderHeroCode() {
  const presetSet = new Set(PRESETS[state.heroPreset] || PRESETS.all);
  const { raw, html } = buildInstallCommands(presetSet, 'agents', 'script');
  const pre = document.getElementById('hero-code-pre');
  if (pre) {
    pre.innerHTML = withLineNumbers(html);
    pre.dataset.raw = raw;
    replayAnim(pre, 'code-animate');
  }
  document.querySelectorAll('[data-hero-preset]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(btn.dataset.heroPreset === state.heroPreset));
  });
}

function switchHeroTab(tabKey) {
  state.winTab = tabKey;
  const installPane = document.getElementById('win-pane-install');
  const topoPane = document.getElementById('win-pane-topology');
  const copyBtn = document.getElementById('hero-copy-btn');
  if (installPane) installPane.hidden = tabKey !== 'install';
  if (topoPane) topoPane.hidden = tabKey !== 'topology';
  if (copyBtn) copyBtn.hidden = tabKey !== 'install';
  updateHeroGlider();
  replayAnim(tabKey === 'install' ? installPane : topoPane, 'code-animate');
}

/* ==========================================================================
 * Section 1: Trio Architecture Router
 * ========================================================================== */
function renderRoute(key) {
  const data = ROUTES[key];
  if (!data) return;
  state.route = key;
  const setAct = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.dataset.active = String(val);
  };
  setAct('pipe-focus', data.active.focus);
  setAct('pipe-ccpm', data.active.ccpm);
  setAct('pipe-tribunal', data.active.tribunal);
  setAct('pipe-verify', data.active.verify);

  const badge = document.getElementById('route-badge');
  const ledger = document.getElementById('route-ledger');
  const handoff = document.getElementById('route-handoff');
  const guard = document.getElementById('route-guard');
  if (badge) badge.textContent = data.badge;
  if (ledger) {
    ledger.textContent = data.ledger;
    replayAnim(ledger, 'code-animate');
  }
  if (handoff) handoff.textContent = data.handoff;
  if (guard) guard.textContent = data.guard;
  updateScenarioSlider();
}

/* ==========================================================================
 * Section 2: Master-Detail Specification Browser (Animated Row Filtering)
 * ========================================================================== */
function renderSpecSidebar() {
  const sidebar = document.getElementById('spec-sidebar');
  if (!sidebar) return;
  const frag = document.createDocumentFragment();

  SKILLS.forEach((skill) => {
    const slot = document.createElement('div');
    slot.className = 'spec-slot';
    slot.dataset.slug = skill.slug;
    slot.dataset.group = skill.group;
    slot.dataset.explicit = String(skill.explicit);
    slot.dataset.filtered = 'in';

    const inner = document.createElement('div');
    inner.className = 'spec-slot-inner';

    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'spec-item';
    btn.setAttribute('role', 'option');
    btn.setAttribute('aria-selected', String(skill.slug === state.activeSlug));
    btn.dataset.slug = skill.slug;

    btn.innerHTML = `
      <span class="spec-item-left">
        <span class="spec-num">${skill.num}</span>
        <span class="spec-name-col">
          <span class="spec-name">${skill.name}</span>
          <span class="spec-slug">${skill.slug}</span>
        </span>
      </span>
      <span class="spec-ver">v${skill.version}</span>
    `;
    btn.addEventListener('click', () => selectSpec(skill.slug));

    inner.appendChild(btn);
    slot.appendChild(inner);
    frag.appendChild(slot);
  });

  sidebar.appendChild(frag);
}

function selectSpec(slug) {
  const skill = SKILLS.find((s) => s.slug === slug);
  if (!skill) return;
  const changed = state.activeSlug !== slug;
  state.activeSlug = slug;

  document.querySelectorAll('.spec-item').forEach((item) => {
    item.setAttribute('aria-selected', String(item.dataset.slug === slug));
  });

  const glyph = document.getElementById('spec-glyph');
  if (glyph) glyph.innerHTML = GLYPHS[skill.slug];

  const setTxt = (id, txt) => {
    const el = document.getElementById(id);
    if (el) el.textContent = txt;
  };
  setTxt('spec-title', skill.name);
  setTxt('spec-slug', skill.slug);
  setTxt('spec-version', `v${skill.version}`);
  setTxt('spec-group', skill.groupLabel);
  setTxt('spec-summary', skill.summary);

  const explicitBadge = document.getElementById('spec-explicit');
  if (explicitBadge) explicitBadge.hidden = !skill.explicit;

  const gh = document.getElementById('spec-github');
  if (gh) gh.href = `${REPO_URL}/tree/main/${skill.slug}`;

  const pillars = document.getElementById('spec-pillars');
  if (pillars) pillars.innerHTML = skill.pillars.map((p) => `<li>${p}</li>`).join('');

  const examples = document.getElementById('spec-examples');
  if (examples) examples.innerHTML = skill.examples.map((ex) => `<div class="spec-example">${ex}</div>`).join('');

  const cmd = `bash scripts/install.sh --skills ${skill.slug} && bash scripts/install.sh --verify`;
  const cmdEl = document.getElementById('spec-single-cmd');
  if (cmdEl) cmdEl.textContent = cmd;

  updateSpecSlider();

  if (changed) {
    replayAnim(document.getElementById('spec-detail'), 'panel-animate');
  }
}

function applySpecFilter(key) {
  state.filter = key;
  let firstVisible = null;
  let activeStillVisible = false;

  document.querySelectorAll('.spec-slot').forEach((slot) => {
    let show = true;
    if (key === 'trio') show = slot.dataset.group === 'trio';
    else if (key === 'specialist') show = slot.dataset.group === 'specialist';
    else if (key === 'explicit') show = slot.dataset.explicit === 'true';

    slot.dataset.filtered = show ? 'in' : 'out';
    slot.setAttribute('aria-hidden', String(!show));
    const btn = slot.querySelector('.spec-item');
    if (btn) btn.tabIndex = show ? 0 : -1;

    if (show && !firstVisible) firstVisible = slot.dataset.slug;
    if (show && slot.dataset.slug === state.activeSlug) activeStillVisible = true;
  });

  updateFilterGlider();
  if (!activeStillVisible && firstVisible) {
    selectSpec(firstVisible);
  }
  // Re-sync vertical slider during & after 260ms row collapse transition
  requestAnimationFrame(updateSpecSlider);
  setTimeout(updateSpecSlider, 140);
  setTimeout(updateSpecSlider, 280);
}

/* ==========================================================================
 * Section 3: Installation & Client Matrix
 * ========================================================================== */
function renderInstallControls() {
  const targetList = document.getElementById('target-list');
  if (targetList) {
    TARGETS.forEach((t) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'target-row';
      btn.setAttribute('role', 'radio');
      btn.setAttribute('aria-checked', String(t.id === state.targetId));
      btn.dataset.targetId = t.id;
      btn.innerHTML = `
        <span class="target-row-name">${t.name}</span>
        <span class="target-row-path">${t.path}</span>
      `;
      btn.addEventListener('click', () => {
        state.targetId = t.id;
        syncInstaller();
      });
      targetList.appendChild(btn);
    });
  }

  const checkGrid = document.getElementById('skill-check-grid');
  if (checkGrid) {
    SKILLS.forEach((s) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'skill-toggle';
      btn.setAttribute('aria-pressed', String(state.selected.has(s.slug)));
      btn.dataset.skillToggle = s.slug;
      btn.innerHTML = `
        <span class="check-mark" aria-hidden="true">
          <svg width="11" height="11" viewBox="0 0 12 12" fill="none">
            <path d="M2.2 6.2L4.9 8.9L9.8 3.4" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </span>
        <span class="skill-toggle-text">
          <span class="skill-toggle-name">${s.name}</span>
          <span class="skill-toggle-slug">${s.slug}</span>
        </span>
      `;
      btn.addEventListener('click', () => toggleSkill(s.slug));
      checkGrid.appendChild(btn);
    });
  }
}

function toggleSkill(slug) {
  if (state.selected.has(slug)) state.selected.delete(slug);
  else state.selected.add(slug);
  syncInstaller();
}

function applyPreset(name) {
  const list = PRESETS[name];
  if (!list) return;
  state.selected = new Set(list);
  syncInstaller();
}

function syncInstaller() {
  const count = state.selected.size;
  const client = TARGETS.find((t) => t.id === state.targetId) || TARGETS[0];

  const counter = document.getElementById('selected-counter');
  if (counter) counter.textContent = `已选 ${count} / ${SKILLS.length}`;
  const status = document.getElementById('installer-target-status');
  if (status) status.textContent = `TARGET: ${client.path}`;

  document.querySelectorAll('[data-target-id]').forEach((row) => {
    row.setAttribute('aria-checked', String(row.dataset.targetId === state.targetId));
  });

  document.querySelectorAll('[data-skill-toggle]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(state.selected.has(btn.dataset.skillToggle)));
  });

  document.querySelectorAll('button[data-preset]').forEach((btn) => {
    const key = btn.dataset.preset;
    const list = PRESETS[key];
    if (key === 'none') {
      btn.disabled = count === 0;
      btn.setAttribute('aria-pressed', 'false');
    } else {
      const match = list.length === count && list.every((s) => state.selected.has(s));
      btn.setAttribute('aria-pressed', String(match));
    }
  });

  const { raw, html } = buildInstallCommands(state.selected, state.targetId, state.osMode);
  const codeWrap = document.getElementById('installer-code-wrap');
  const emptyBox = document.getElementById('installer-empty');
  const copyBtn = document.getElementById('copy-installer-btn');

  if (count === 0) {
    if (codeWrap) codeWrap.hidden = true;
    if (emptyBox) emptyBox.hidden = false;
    if (copyBtn) copyBtn.disabled = true;
  } else {
    if (codeWrap) codeWrap.hidden = false;
    if (emptyBox) emptyBox.hidden = true;
    if (copyBtn) copyBtn.disabled = false;
    const codeEl = document.getElementById('installer-code');
    if (codeEl) {
      codeEl.innerHTML = withLineNumbers(html);
      codeEl.dataset.raw = raw;
      replayAnim(codeEl, 'code-animate');
    }
  }
}

/* ==========================================================================
 * Bootstrap
 * ========================================================================== */
function init() {
  initThemeControl('dsf-spec-theme');
  initScrollRail();
  initNavScrollSpy();
  renderHeroCode();
  renderSpecSidebar();
  selectSpec(state.activeSlug);
  renderInstallControls();
  renderRoute(state.route);
  syncInstaller();

  updateHeroGlider = attachHorizontalGlider('#hero-win-tabs', '.window-glider', '.window-tab');
  updateFilterGlider = attachHorizontalGlider('#spec-filter-tabs', '.filter-glider', '.filter-btn');
  updateOsGlider = attachHorizontalGlider('#os-tabs', '.window-glider', '.window-tab');
  updateScenarioSlider = createVerticalSlider('scenario-list', 'scenario-slider', '.scenario-btn[aria-selected="true"]');
  updateSpecSlider = createVerticalSlider('spec-sidebar', 'spec-slider', '.spec-slot[data-filtered="in"] .spec-item[aria-selected="true"]');

  wireKeyboardTabs('#hero-win-tabs', (tab) => switchHeroTab(tab.dataset.winTab));
  wireKeyboardTabs('#scenario-list', (tab) => renderRoute(tab.dataset.route));
  wireKeyboardTabs('#spec-filter-tabs', (tab) => applySpecFilter(tab.dataset.filter));
  wireKeyboardTabs('#os-tabs', (tab) => {
    state.osMode = tab.dataset.os;
    updateOsGlider();
    syncInstaller();
  });

  document.querySelectorAll('[data-hero-preset]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.heroPreset = btn.dataset.heroPreset;
      renderHeroCode();
    });
  });

  document.getElementById('hero-copy-btn')?.addEventListener('click', (e) => {
    const raw = document.getElementById('hero-code-pre')?.dataset.raw || '';
    copyToClipboard(raw, e.currentTarget, TOAST_ID);
  });

  document.getElementById('spec-copy-cmd')?.addEventListener('click', (e) => {
    const cmd = document.getElementById('spec-single-cmd')?.textContent || '';
    copyToClipboard(cmd, e.currentTarget, TOAST_ID);
  });

  document.querySelectorAll('button[data-preset]').forEach((btn) => {
    btn.addEventListener('click', () => applyPreset(btn.dataset.preset));
  });

  document.getElementById('restore-all-btn')?.addEventListener('click', () => applyPreset('all'));

  document.getElementById('copy-installer-btn')?.addEventListener('click', (e) => {
    const raw = document.getElementById('installer-code')?.dataset.raw || '';
    copyToClipboard(raw, e.currentTarget, TOAST_ID);
  });

  document.getElementById('copy-validate-btn')?.addEventListener('click', (e) => {
    const cmd = ['git pull', 'python3 scripts/validate.py', 'bash scripts/install.sh --verify'].join('\n');
    copyToClipboard(cmd, e.currentTarget, TOAST_ID);
  });

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => gliderUpdaters.forEach((fn) => fn()));
  }
  state.ready = true;
}

init();
