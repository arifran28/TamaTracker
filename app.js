/* TamaTracker — coleção de personagens por modelo, com data de marcação */
(() => {
  'use strict';

  const DATA = window.TAMA_DATA || { models: [], characters: {} };
  const STORAGE_KEY = 'tamaProgress';
  const MODEL_KEY = 'tamaModel';
  const APP_VERSION = '1.3.0';

  const $ = (id) => document.getElementById(id);
  const modelSelect = $('modelSelect');
  const charGrid = $('charGrid');
  const stats = $('stats');
  const percent = $('percent');
  const progressFill = $('progressFill');
  const searchInput = $('searchInput');
  const emptyState = $('emptyState');
  const toastEl = $('toast');

  let progress = loadProgress();
  let currentModel = loadModel();
  let filter = 'all';
  let query = '';
  let activeChar = null;
  let deferredInstallPrompt = null;
  let toastTimer = null;

  function loadProgress() {
    try {
      const raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');
      if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return {};
      // Converte marcações antigas (dd/mm/aaaa) para ISO (aaaa-mm-dd)
      Object.keys(raw).forEach((id) => {
        const m = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(raw[id]);
        if (m) raw[id] = `${m[3]}-${m[2]}-${m[1]}`;
      });
      return raw;
    } catch {
      return {};
    }
  }

  function saveProgress() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(progress));
    } catch (err) {
      showToast('Não foi possível salvar: armazenamento cheio.');
    }
  }

  function loadModel() {
    const param = new URLSearchParams(location.search).get('model');
    if (param && DATA.characters[param]) return param;
    const saved = localStorage.getItem(MODEL_KEY);
    if (saved && DATA.characters[saved]) return saved;
    return DATA.models[0] ? DATA.models[0].key : '';
  }

  function esc(str) {
    return String(str).replace(/[&<>"']/g, (c) => (
      { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
    ));
  }

  function todayISO() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }

  function formatDate(value) {
    if (!value) return '';
    // Compatibilidade com marcações antigas no formato dd/mm/aaaa
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
    if (match) return `${match[3]}/${match[2]}/${match[1]}`;
    return value;
  }

  function initials(name) {
    return name.split(/[\s\-&]+/).filter(Boolean).slice(0, 2)
      .map((w) => w[0].toUpperCase()).join('') || '?';
  }

  function avatarHTML(char) {
    return `<div class="avatar missing" aria-hidden="true">${esc(initials(char.name))}</div>`;
  }

  function spriteHTML(char) {
    if (char.icon) {
      return `<img src="${esc(char.icon)}" alt="${esc(char.name)}"
        data-avatar="${esc(initials(char.name))}" loading="lazy" decoding="async">`;
    }
    return avatarHTML(char);
  }

  // Se um arquivo de ícone faltar ou for adicionado incorretamente, mostra avatar em vez de imagem quebrada
  document.addEventListener('error', (event) => {
    const el = event.target;
    if (el.tagName === 'IMG' && el.dataset.avatar) {
      const av = document.createElement('div');
      av.className = 'avatar missing';
      av.textContent = el.dataset.avatar;
      el.replaceWith(av);
    }
  }, true);

  function showToast(message, undo) {
    clearTimeout(toastTimer);
    toastEl.hidden = false;
    toastEl.innerHTML = `<span>${esc(message)}</span>`;
    if (undo) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = 'Desfazer';
      btn.addEventListener('click', () => {
        undo();
        toastEl.hidden = true;
        render();
      });
      toastEl.appendChild(btn);
    }
    toastTimer = setTimeout(() => { toastEl.hidden = true; }, undo ? 4500 : 2600);
  }

  // Popula o seletor de modelos
  DATA.models.forEach((model) => {
    const opt = document.createElement('option');
    opt.value = model.key;
    opt.textContent = model.name;
    modelSelect.appendChild(opt);
  });
  modelSelect.value = currentModel;

  function getModelInfo(key) {
    return DATA.models.find((m) => m.key === key);
  }

  function render() {
    const chars = DATA.characters[currentModel] || [];
    const modelInfo = getModelInfo(currentModel);
    charGrid.innerHTML = '';

    const normalizedQuery = query.trim().toLocaleLowerCase('pt-BR');
    const visible = chars.filter((char) => {
      const obtained = Boolean(progress[char.id]);
      if (filter === 'obtained' && !obtained) return false;
      if (filter === 'missing' && obtained) return false;
      if (normalizedQuery && !char.name.toLocaleLowerCase('pt-BR').includes(normalizedQuery)) return false;
      return true;
    });

    const obtainedTotal = chars.filter((c) => Boolean(progress[c.id])).length;
    const pct = chars.length ? Math.round((obtainedTotal / chars.length) * 100) : 0;
    stats.textContent = `${obtainedTotal} de ${chars.length} obtidos em ${modelInfo ? modelInfo.name : ''}`;
    percent.textContent = `${pct}%`;
    progressFill.style.width = `${pct}%`;

    const frag = document.createDocumentFragment();
    let currentGroup = null;
    visible.forEach((char) => {
      if (char.group && char.group !== currentGroup) {
        currentGroup = char.group;
        const title = document.createElement('div');
        title.className = 'group-title';
        title.textContent = currentGroup;
        frag.appendChild(title);
      }
      const recordDate = progress[char.id];
      const isObtained = Boolean(recordDate);
      const card = document.createElement('div');
      card.className = `card ${isObtained ? 'obtained' : ''}`;
      card.dataset.id = char.id;
      card.tabIndex = 0;
      card.setAttribute('role', 'button');
      card.setAttribute('aria-pressed', String(isObtained));
      card.setAttribute('aria-label', `${char.name}, ${isObtained ? 'obtido em ' + formatDate(recordDate) : 'não obtido'}`);
      card.innerHTML = `
        <span class="card-check" aria-hidden="true">✓</span>
        ${spriteHTML(char)}
        <div class="name">${esc(char.name)}${char.gender ? `<span class="gender" title="${esc(char.gender)}">${char.gender === 'Masculino' ? '♂' : '♀'}</span>` : ''}</div>
        <div class="date" data-action="date" title="Toque para alterar a data">${isObtained ? 'Obtido em ' + formatDate(recordDate) : 'Não obtido'}</div>
        <button type="button" class="card-info" data-action="info" title="Detalhes">i</button>
      `;
      frag.appendChild(card);
    });
    charGrid.appendChild(frag);
    emptyState.hidden = visible.length > 0;
  }

  function toggleChar(char, date) {
    if (progress[char.id]) {
      const previous = progress[char.id];
      delete progress[char.id];
      saveProgress();
      showToast(`${char.name} desmarcado`, () => { progress[char.id] = previous; saveProgress(); });
    } else {
      progress[char.id] = date || todayISO();
      saveProgress();
      showToast(`${char.name} marcado como obtido!`);
    }
    render();
  }

  function findChar(id) {
    return (DATA.characters[currentModel] || []).find((c) => c.id === id);
  }

  // Interações na grade (delegação de eventos)
  charGrid.addEventListener('click', (event) => {
    const card = event.target.closest('.card');
    if (!card) return;
    const char = findChar(card.dataset.id);
    if (!char) return;

    const action = event.target.dataset.action;
    if (action === 'info') {
      openDetail(char, false);
    } else if (action === 'date' && progress[char.id]) {
      openDetail(char, true);
    } else {
      toggleChar(char);
    }
  });

  charGrid.addEventListener('keydown', (event) => {
    if (event.key !== 'Enter' && event.key !== ' ') return;
    const card = event.target.closest('.card');
    if (!card || event.target.tagName === 'BUTTON') return;
    event.preventDefault();
    const char = findChar(card.dataset.id);
    if (char) toggleChar(char);
  });

  modelSelect.addEventListener('change', () => {
    currentModel = modelSelect.value;
    localStorage.setItem(MODEL_KEY, currentModel);
    query = '';
    searchInput.value = '';
    render();
  });

  searchInput.addEventListener('input', () => {
    query = searchInput.value;
    render();
  });

  document.querySelectorAll('.filter').forEach((btn) => {
    btn.addEventListener('click', () => {
      filter = btn.dataset.filter;
      document.querySelectorAll('.filter').forEach((b) => b.classList.toggle('active', b === btn));
      render();
    });
  });

  /* ---- Modal de detalhes ---- */
  function openDetail(char, focusDate) {
    activeChar = char;
    const obtained = Boolean(progress[char.id]);
    const modelInfo = getModelInfo(currentModel);

    $('detailSprite').innerHTML = spriteHTML(char);
    $('detailName').textContent = char.name;
    $('detailModel').textContent = `${modelInfo ? modelInfo.name : ''} • ${char.id.split(':')[0].toUpperCase()}`;

    const status = $('detailStatus');
    status.textContent = obtained ? `✓ Obtido em ${formatDate(progress[char.id])}` : 'Ainda não obtido';
    status.className = `detail-status ${obtained ? 'obtained' : 'missing'}`;

    const dateInput = $('detailDate');
    dateInput.hidden = !obtained;
    $('detailDateLabel').hidden = !obtained;
    dateInput.value = obtained && /^\d{4}-\d{2}-\d{2}$/.test(progress[char.id])
      ? progress[char.id] : todayISO();

    const note = $('detailNote');
    note.hidden = Boolean(char.icon);
    if (!char.icon) {
      const slug = char.id.split(':').slice(1).join(':');
      note.textContent = `Sem sprite na wiki. Para adicionar um ícone, salve um PNG em ${currentModel}/${slug}.png e execute python3 scripts/baixar_icones.py`;
    }

    $('detailToggle').textContent = obtained ? 'Desmarcar personagem' : 'Marcar como obtido (hoje)';
    $('detailWiki').href = char.wiki || '#';
    openModal('detailModal');
    if (focusDate && obtained) dateInput.focus();
  }

  $('detailToggle').addEventListener('click', () => {
    if (activeChar) {
      toggleChar(activeChar);
      closeModals();
    }
  });

  $('detailDate').addEventListener('change', (event) => {
    if (!activeChar || !progress[activeChar.id]) return;
    progress[activeChar.id] = event.target.value || todayISO();
    saveProgress();
    render();
    openDetail(activeChar, false);
    showToast('Data atualizada!');
  });

  /* ---- Modais genéricos ---- */
  function openModal(id) {
    closeModals();
    $(id).hidden = false;
  }
  function closeModals() {
    document.querySelectorAll('.modal-backdrop').forEach((m) => { m.hidden = true; });
  }
  document.querySelectorAll('[data-close]').forEach((btn) => btn.addEventListener('click', closeModals));
  document.querySelectorAll('.modal-backdrop').forEach((back) => {
    back.addEventListener('click', (e) => { if (e.target === back) closeModals(); });
  });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeModals(); });

  /* ---- Fontes dos ícones ---- */
  function renderSources() {
    $('sourcesList').innerHTML = DATA.models.map((m) => `
      <div class="source-item">
        <strong>${esc(m.name)}</strong>
        <a href="${esc(m.wikiCategory)}" target="_blank" rel="noopener">${esc(m.wikiLabel || 'Lista de personagens na Tamagotchi Wiki')} ↗</a>
        ${m.wikiCards ? `<a href="${esc(m.wikiCards)}" target="_blank" rel="noopener">DLCs e cartões na Tamagotchi Wiki ↗</a>` : ''}
        ${m.official ? `<a href="${esc(m.official)}" target="_blank" rel="noopener">Site oficial Bandai ↗</a>` : ''}
        <div class="path">Pasta local: <code>${esc(m.key)}/</code> (${(DATA.characters[m.key] || []).length} personagens)</div>
      </div>
    `).join('');
  }
  renderSources();
  $('btnSources').addEventListener('click', () => openModal('sourcesModal'));

  /* ---- Backup e opções ---- */
  $('btnSettings').addEventListener('click', () => openModal('settingsModal'));

  $('btnExport').addEventListener('click', () => {
    const payload = { app: 'TamaTracker', version: 1, exportedAt: new Date().toISOString(), progress };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `tamatracker-backup-${todayISO()}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    showToast('Backup exportado!');
  });

  $('btnImport').addEventListener('click', () => $('importFile').click());
  $('importFile').addEventListener('change', (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(reader.result);
        const imported = parsed && parsed.progress ? parsed.progress : parsed;
        if (!imported || typeof imported !== 'object' || Array.isArray(imported)) throw new Error('formato');
        progress = imported;
        saveProgress();
        render();
        closeModals();
        showToast('Backup importado!');
      } catch {
        showToast('Arquivo inválido. Use um backup do TamaTracker.');
      }
      event.target.value = '';
    };
    reader.readAsText(file);
  });

  $('btnClearModel').addEventListener('click', () => {
    const modelInfo = getModelInfo(currentModel);
    if (!confirm(`Apagar todas as marcações de ${modelInfo ? modelInfo.name : currentModel}?`)) return;
    (DATA.characters[currentModel] || []).forEach((c) => delete progress[c.id]);
    saveProgress();
    render();
    closeModals();
    showToast('Marcações do modelo apagadas.');
  });

  $('btnClearAll').addEventListener('click', () => {
    if (!confirm('Apagar TODA a coleção de todos os modelos?')) return;
    progress = {};
    saveProgress();
    render();
    closeModals();
    showToast('Coleção apagada.');
  });

  /* ---- Instalação do PWA ---- */
  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  if (!isStandalone) {
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      deferredInstallPrompt = e;
      $('btnInstall').hidden = false;
    });
    $('btnInstall').addEventListener('click', async () => {
      if (!deferredInstallPrompt) return;
      deferredInstallPrompt.prompt();
      await deferredInstallPrompt.userChoice;
      deferredInstallPrompt = null;
      $('btnInstall').hidden = true;
    });
    window.addEventListener('appinstalled', () => { $('btnInstall').hidden = true; });
  }

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js')
        .then(() => console.log('Service Worker registrado!'))
        .catch((err) => console.error('Erro no Service Worker:', err));
    });
  }

  /* ---- Verificação e atualização do app ---- */
  $('appVersion').textContent = APP_VERSION;

  let mensagemNova = '';

  async function buscarVersaoNova() {
    const resp = await fetch(`./version.json?t=${Date.now()}`, { cache: 'no-store' });
    if (!resp.ok) throw new Error('resposta inválida');
    const info = await resp.json();
    mensagemNova = info.mensagem || '';
    return String(info.version || '');
  }

  let versaoNova = null;

  function mostrarAtualizacao(nova) {
    versaoNova = nova;
    $('updateText').textContent = `Nova versão ${nova} disponível (você usa a ${APP_VERSION}). ${mensagemNova} Suas marcações são mantidas.`.replace(/\s+/g, ' ');
    $('updateBanner').hidden = false;
    $('btnUpdateNow').hidden = false;
  }

  async function verificarAtualizacao(manual) {
    const status = $('updateStatus');
    if (!navigator.onLine) {
      if (manual) status.textContent = 'Sem conexão. Tente de novo quando estiver online.';
      return;
    }
    if (manual) status.textContent = 'Verificando...';
    try {
      const nova = await buscarVersaoNova();
      if (nova && nova !== APP_VERSION) {
        if (sessionStorage.getItem('tamaUpdateTry') === nova) {
          status.textContent = `A versão ${nova} não foi aplicada neste navegador. Feche todas as abas do app e abra de novo. Se continuar, use Ctrl+Shift+R.`;
          return;
        }
        mostrarAtualizacao(nova);
        status.textContent = `Atualização disponível: versão ${nova}.`;
      } else {
        sessionStorage.removeItem('tamaUpdateTry');
        status.textContent = 'Você está com a versão mais recente.';
        if (manual) showToast('Você já está na versão mais recente.');
      }
    } catch {
      if (manual) status.textContent = 'Não foi possível verificar agora.';
    }
  }

  async function atualizarApp() {
    if (!navigator.onLine) {
      showToast('Conecte-se à internet para atualizar.');
      return;
    }
    const botoes = [$('btnUpdate'), $('btnUpdateNow')];
    botoes.forEach((b) => { b.disabled = true; b.textContent = 'Atualizando...'; });
    try {
      const regs = 'serviceWorker' in navigator ? await navigator.serviceWorker.getRegistrations() : [];
      await Promise.all(regs.map((r) => r.unregister()));
      if ('caches' in window) {
        const keys = await caches.keys();
        await Promise.all(keys.map((k) => caches.delete(k)));
      }
      await Promise.all(['./index.html', './styles.css', './app.js', './data/tamas.js', './version.json']
        .map((url) => fetch(url, { cache: 'reload' })));
    } catch {
      botoes.forEach((b) => { b.disabled = false; b.textContent = 'Atualizar'; });
      showToast('Não foi possível atualizar. Tente de novo.');
      return;
    }
    if (versaoNova) sessionStorage.setItem('tamaUpdateTry', versaoNova);
    location.reload();
  }

  $('btnUpdate').addEventListener('click', atualizarApp);
  $('btnUpdateNow').addEventListener('click', atualizarApp);
  $('btnCheckUpdate').addEventListener('click', () => verificarAtualizacao(true));
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) verificarAtualizacao(false);
  });
  verificarAtualizacao(false);

  /* ---- Exportar a coleção em PDF (caixa de impressão → "Salvar como PDF") ---- */
  function montarRelatorio() {
    const partes = [`<header class="print-head"><h1>TamaTracker · Minha coleção</h1>
      <p>Gerado em ${esc(formatDate(todayISO()))}</p></header>`];
    DATA.models.forEach((model) => {
      const chars = DATA.characters[model.key] || [];
      const obtidos = chars.filter((c) => progress[c.id]).length;
      const pct = chars.length ? Math.round((obtidos / chars.length) * 100) : 0;
      partes.push(`<section class="print-model"><h2>${esc(model.name)}</h2>
        <p class="print-summary">${obtidos} de ${chars.length} obtidos (${pct}%)</p>`);
      let grupo = null;
      let aberto = false;
      chars.forEach((char) => {
        if (!aberto || char.group !== grupo) {
          if (aberto) partes.push('</div>');
          grupo = char.group;
          aberto = true;
          partes.push(`<h3 class="print-group">${esc(grupo || 'Personagens')}</h3><div class="print-grid">`);
        }
        const data = progress[char.id];
        const imagem = char.icon ? `<img src="${esc(char.icon)}" alt="">` : '<span class="print-noimg"></span>';
        const sexo = char.gender ? ` ${char.gender === 'Masculino' ? '♂' : '♀'}` : '';
        partes.push(`<div class="print-item${data ? ' ok' : ''}">${imagem}
          <span class="print-name">${esc(char.name)}${sexo}</span>
          <span class="print-status">${data ? '✓ ' + esc(formatDate(data)) : 'Não obtido'}</span></div>`);
      });
      if (aberto) partes.push('</div>');
      partes.push('</section>');
    });
    const area = document.createElement('div');
    area.id = 'printArea';
    area.className = 'print-area';
    area.innerHTML = partes.join('');
    return area;
  }

  async function gerarPDF() {
    const area = montarRelatorio();
    document.body.appendChild(area);
    await Promise.all([...area.querySelectorAll('img')].map((img) => (img.complete ? null
      : new Promise((resolve) => { img.onload = resolve; img.onerror = resolve; }))));
    const tituloOriginal = document.title;
    const depois = () => {
      area.remove();
      document.title = tituloOriginal;
      window.removeEventListener('afterprint', depois);
    };
    document.title = `TamaTracker - Coleção ${todayISO()}`;
    window.addEventListener('afterprint', depois);
    window.print();
  }

  $('btnPdf').addEventListener('click', () => {
    closeModals();
    gerarPDF();
  });

  render();
})();
