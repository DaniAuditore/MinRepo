const app = document.querySelector('#app');

const STORAGE_VERSION = 1;
const STORAGE_KEY = 'minrepo:hazlo:v1';

const CATEGORY_OPTIONS = ['Cambio Climático', 'NNA', 'LGBTQ+', 'Pueblos Indígenas', 'PCD', 'Tortura'];
const POSITION_OPTIONS = ['all', 'Copatrocina', 'Observa', 'Negocia'];
const SORT_OPTIONS = ['name', 'sensitivity', 'year', 'session', 'item'];

const FIGMA_ASSETS = {
  loginLogo: 'assets/figma-beta/ministry-logo-block.svg',
  menu: 'assets/figma-beta/menu.svg',
  wordmark: 'assets/figma-beta/wordmark.svg',
  notification: 'assets/figma-beta/notification.svg',
  document: 'assets/figma-beta/document.svg',
  logout: 'assets/figma-beta/logout.svg',
  avatar: 'assets/figma-beta/avatar.svg',
  clock: 'assets/figma-beta/clock.svg',
  star: 'assets/figma-beta/star.svg',
  plus: 'assets/figma-beta/plus.svg',
  sort: 'assets/figma-beta/sort.svg',
};

const sensitivityWeight = { Alta: 3, Media: 2, Baja: 1 };
const statusClass = { Alta: 'status-red', Media: 'status-yellow', Baja: 'status-green' };
const taskColumnLabel = { todo: 'Sin empezar', urgent: 'Urgente', progress: 'En progreso', done: 'Completado' };
const taskColumnColor = { todo: 'var(--red)', urgent: 'var(--yellow)', progress: 'var(--blue)', done: 'var(--green)' };

const fixtureRecords = [
  {
    id: 'res-hrc-58-l12',
    title: 'Fomento de la Cooperación Técnica y el Desarrollo de Capacidades en la Esfera de los Derechos Humanos',
    item: 'ÍTEM L',
    group: 'Lorem Group',
    year: '2025',
    sensitivity: 'Alta',
    categories: ['Cambio Climático', 'NNA', 'Pueblos Indígenas'],
    position: 'Copatrocina',
    status: 'En revisión',
    modifiedDate: '05/10/2025',
    nomenclature: 'A/HRC/58/L.12',
    nomenclatureDraft: 'A/HRC/58/L.12/Rev.1',
    copatronage: 'Sí',
    adoptionType: 'Consenso',
    misgin: 'Coordinar redacción final con misión en Ginebra y revisar lenguaje operativo.',
    didehu: 'Validar coherencia con compromisos bilaterales y seguimiento anual.',
    observations: 'Mantener observaciones históricas disponibles para la próxima sesión.',
    periodicity: 'Anual',
    composition: 'Chile, México, Costa Rica y Uruguay',
    summary: 'Documento de seguimiento para cooperación técnica, capacidades institucionales y agenda de derechos humanos.',
    favorite: true,
    comments: ['Revisar lenguaje operativo con misión permanente.'],
    sessionIds: ['session-hrc-58'],
  },
  {
    id: 'res-protection-processes',
    title: 'Promoción y protección de los derechos humanos en procesos internacionales',
    item: 'ÍTEM 3',
    group: 'Core Group',
    year: '2024',
    sensitivity: 'Media',
    categories: ['LGBTQ+', 'Tortura'],
    position: 'Observa',
    status: 'Negociación',
    modifiedDate: '05/10/2025',
    nomenclature: 'A/HRC/57/L.07',
    nomenclatureDraft: 'A/HRC/57/L.07/Draft',
    copatronage: 'En evaluación',
    adoptionType: 'Votación',
    misgin: 'Levantar sensibilidad política antes de circular comentarios.',
    didehu: 'Preparar minuta breve para jefatura.',
    observations: 'Tema sensible por cruces con estándares internacionales.',
    periodicity: 'Bianual',
    composition: 'Core Group regional y países observadores',
    summary: 'Ficha de continuidad para proteger estándares internacionales y registrar posición chilena durante la negociación.',
    favorite: false,
    comments: [],
    sessionIds: ['session-hrc-57'],
  },
  {
    id: 'res-regional-followup',
    title: 'Informe sobre mecanismos de cooperación y seguimiento regional',
    item: 'ÍTEM 7',
    group: 'Chile',
    year: '2023',
    sensitivity: 'Baja',
    categories: ['PCD', 'Pueblos Indígenas'],
    position: 'Negocia',
    status: 'Archivada',
    modifiedDate: '05/10/2025',
    nomenclature: 'A/HRC/55/L.21',
    nomenclatureDraft: '',
    copatronage: 'No',
    adoptionType: 'Consenso',
    misgin: 'Sin alertas vigentes.',
    didehu: 'Archivo histórico de consulta.',
    observations: 'Usar como referencia para continuidad regional.',
    periodicity: 'Anual',
    composition: 'Chile y delegaciones asociadas',
    summary: 'Registro histórico para seguimiento regional, cooperación técnica y compromisos de implementación.',
    favorite: false,
    comments: [],
    sessionIds: ['session-upr-2024'],
  },
];

const fixtureSessions = [
  { id: 'session-hrc-58', name: '58° Consejo de Derechos Humanos', type: 'Ordinaria', dateRange: '24 febrero - 04 abril 2025', featured: 'featured-yellow', recordIds: ['res-hrc-58-l12'] },
  { id: 'session-cooperation-special', name: 'Sesión especial sobre cooperación técnica', type: 'Especial', dateRange: '16 mayo 2025', featured: 'featured-purple', recordIds: ['res-hrc-58-l12', 'res-regional-followup'] },
  { id: 'session-hrc-57', name: '57° Consejo de Derechos Humanos', type: 'Ordinaria', dateRange: '09 septiembre - 11 octubre 2024', featured: '', recordIds: ['res-protection-processes'] },
  { id: 'session-upr-2024', name: 'Examen Periódico Universal', type: 'Especial', dateRange: '20 enero - 31 enero 2024', featured: '', recordIds: ['res-regional-followup'] },
];

const fixtureTasks = [
  { id: 'task-position-brief', title: 'Preparar minuta de posición', status: 'todo', due: '14 mar', assignee: 'CR', recordId: 'res-hrc-58-l12', sessionId: 'session-hrc-58' },
  { id: 'task-voting-history', title: 'Revisar historial de votación', status: 'todo', due: '28 mar', assignee: 'CR', recordId: 'res-protection-processes', sessionId: 'session-hrc-57' },
  { id: 'task-core-text', title: 'Validar texto del Core Group', status: 'urgent', due: '14 mar', assignee: 'CR', recordId: 'res-hrc-58-l12', sessionId: 'session-hrc-58' },
  { id: 'task-comments', title: 'Enviar observaciones', status: 'urgent', due: '28 mar', assignee: 'CR', recordId: 'res-regional-followup', sessionId: 'session-cooperation-special' },
  { id: 'task-complete-card', title: 'Completar ficha 2025', status: 'progress', due: '14 mar', assignee: 'CR', recordId: 'res-hrc-58-l12', sessionId: 'session-hrc-58' },
  { id: 'task-coordinate', title: 'Coordinar comentarios', status: 'progress', due: '28 mar', assignee: 'CR', recordId: 'res-protection-processes', sessionId: 'session-hrc-57' },
  { id: 'task-nomenclature', title: 'Cargar nomenclatura', status: 'done', due: '14 mar', assignee: 'CR', recordId: 'res-regional-followup', sessionId: 'session-upr-2024' },
  { id: 'task-categories', title: 'Actualizar categorías', status: 'done', due: '28 mar', assignee: 'CR', recordId: 'res-hrc-58-l12', sessionId: 'session-cooperation-special' },
];

function clone(value) { return JSON.parse(JSON.stringify(value)); }
function normalizeRecord(record) {
  return {
    ...record,
    categories: Array.isArray(record.categories) ? record.categories : [],
    comments: Array.isArray(record.comments) ? record.comments : [],
    sessionIds: Array.isArray(record.sessionIds) && record.sessionIds.length ? record.sessionIds : [fixtureSessions[0]?.id].filter(Boolean),
    nomenclatureDraft: record.nomenclatureDraft || '',
    copatronage: record.copatronage || 'En evaluación',
    adoptionType: record.adoptionType || record.adoption || 'Consenso',
    misgin: record.misgin || '',
    didehu: record.didehu || '',
    observations: record.observations || record.observacionesAdicionales || '',
  };
}
function defaultState() {
  return {
    version: STORAGE_VERSION,
    records: clone(fixtureRecords).map(normalizeRecord),
    sessions: clone(fixtureSessions),
    tasks: clone(fixtureTasks),
    filters: { query: '', categories: [], position: 'all', year: 'all', sort: 'name' },
    sessionFilters: { query: '', type: 'all' },
  };
}
function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return defaultState();
    const parsed = JSON.parse(raw);
    if (!parsed || parsed.version !== STORAGE_VERSION) return defaultState();
    const fresh = defaultState();
    return { ...fresh, ...parsed, records: (parsed.records || fresh.records).map(normalizeRecord), filters: { ...fresh.filters, ...(parsed.filters || {}) }, sessionFilters: { ...fresh.sessionFilters, ...(parsed.sessionFilters || {}) } };
  } catch (error) {
    console.warn('Prototype storage ignored:', error);
    return defaultState();
  }
}

let state = loadState();
function saveState() { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }
function resetPrototypeState() { localStorage.removeItem(STORAGE_KEY); state = defaultState(); render(); showToast('Prototipo reiniciado'); }
function escapeHtml(value = '') { return String(value).replace(/[&<>'"]/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[char])); }
function routeTo(name, params = {}) { const query = new URLSearchParams(params).toString(); return query ? `${name}?${query}` : name; }
function go(route, params = {}) { window.location.hash = routeTo(route, params); }
function parseRoute() { const hash = window.location.hash.replace(/^#/, '') || 'login'; const [name, query = ''] = hash.split('?'); return { name, params: Object.fromEntries(new URLSearchParams(query)) }; }
function findRecord(id) { return state.records.find((record) => record.id === id); }
function findSession(id) { return state.sessions.find((session) => session.id === id); }
function findTask(id) { return state.tasks.find((task) => task.id === id); }
function fallbackRecord() { return state.records[0]; }
function fallbackSession() { return state.sessions[0]; }
function mount(html) { app.innerHTML = html; bindCommonActions(); }
function figmaImage(name, className, alt, fallback = '') {
  return `<span class="${className} figma-asset-wrap"><span class="asset-fallback">${fallback}</span><img src="${FIGMA_ASSETS[name]}" alt="${escapeHtml(alt)}" onload="this.parentElement.classList.add('asset-loaded')" onerror="this.remove()" /></span>`;
}

function renderAppBar() {
  return `<header class="topbar"><div class="brand"><button class="menu-button image-button" data-drawer-open aria-label="Abrir menú de navegación">${figmaImage('menu', 'menu-asset', 'Menú', '☰')}</button>${figmaImage('wordmark', 'brand-logo', 'Ministerio de Relaciones Exteriores', '<span class="logo-mark">GOB</span><span class="brand-text">Ministerio de Relaciones Exteriores<br />Subsecretaría de Relaciones Exteriores</span>')}</div><nav class="top-actions" aria-label="Navegación principal"><button class="icon-button image-button" data-notifications title="Notificaciones">${figmaImage('notification', 'top-icon', 'Notificaciones', '⌕')}</button><button class="icon-button image-button" data-route="tareas" title="Tareas">${figmaImage('document', 'top-icon', 'Tareas', '☑')}</button><div class="user-card"><span class="avatar">${figmaImage('avatar', 'avatar-asset', 'José Nesvara Vidal', 'JN')}</span><span class="user-copy"><strong>José Nesvara Vidal</strong><button class="logout-button" data-route="login" type="button">Cerrar sesión ${figmaImage('logout', 'logout-icon', 'Cerrar sesión', '↪')}</button></span></div></nav></header><div class="notification-popover hidden" data-notification-popover><strong>Notificaciones</strong><p>2 fichas requieren revisión antes de la próxima sesión.</p><p>Hay ${state.tasks.filter((task) => task.status === 'urgent').length} tareas urgentes pendientes.</p></div>${renderNavDrawer()}`;
}

function renderNavDrawer() {
  const route = parseRoute().name;
  const items = [
    ['biblioteca', 'Biblioteca', 'B'],
    ['registrar', 'Añadir resolución', '+'],
    ['sesiones', 'Sesiones', 'S'],
    ['stats', 'Estadísticas', '%'],
  ];
  return `<div class="drawer-backdrop hidden" data-drawer-backdrop><aside class="nav-drawer" aria-label="Menú lateral"><nav>${items.map(([target, label, icon]) => `<button class="drawer-link ${route === target ? 'active' : ''}" data-route="${target}"><span class="drawer-icon" aria-hidden="true">${icon}</span><span>${label}</span></button>`).join('')}</nav></aside></div>`;
}

function renderLogin() {
  mount(`<main class="screen login-screen"><section class="login-main"><form class="login-card" data-login>${figmaImage('loginLogo', 'login-logo', 'Gobierno de Chile', '<span class="logo-mark">GOB</span>')}<h1 class="login-title">REPOSITORIO DIGITAL</h1><label class="field sr-label">Usuario<input class="input" name="user" autocomplete="username" placeholder="Usuario" /></label><label class="field sr-label">Contraseña<input class="input" name="password" type="password" autocomplete="current-password" placeholder="Contraseña" /></label><button class="primary-button login-submit" type="submit">Ingresar</button></form></section></main>`);
}

function renderFilters() {
  const years = [...new Set(state.records.map((record) => record.year))].sort((a, b) => b.localeCompare(a));
  return `<aside class="filters"><h2>Categorías</h2><div class="chips" aria-label="Filtros de categoría">${CATEGORY_OPTIONS.map((chip) => `<button class="chip ${state.filters.categories.includes(chip) ? 'active' : ''}" data-filter-chip="${escapeHtml(chip)}">${escapeHtml(chip)}</button>`).join('')}<button class="chip add-chip" type="button" aria-label="Agregar categoría">${figmaImage('plus', 'chip-plus', 'Agregar categoría', '+')}</button></div><p class="filter-label">Posición de Chile</p><select class="select" data-filter-position>${POSITION_OPTIONS.map((position) => `<option value="${position}" ${state.filters.position === position ? 'selected' : ''}>${position === 'all' ? 'Todas las posiciones' : position}</option>`).join('')}</select><p class="filter-label">Año</p><select class="select" data-filter-year><option value="all" ${state.filters.year === 'all' ? 'selected' : ''}>Todos los años</option>${years.map((year) => `<option value="${year}" ${state.filters.year === year ? 'selected' : ''}>${year}</option>`).join('')}</select><button class="ghost-button" data-clear-filters>Limpiar filtros</button><button class="ghost-button danger" data-reset-prototype>Reiniciar prototipo</button></aside>`;
}

function recordMatchesQuery(record, query) {
  if (!query) return true;
  const haystack = [record.title, record.item, record.group, record.year, record.sensitivity, record.position, record.nomenclature, ...record.categories].join(' ').toLowerCase();
  return haystack.includes(query.toLowerCase());
}
function selectRecords({ sessionId } = {}) {
  const session = sessionId ? findSession(sessionId) : null;
  const allowedIds = session ? session.recordIds : null;
  return state.records.filter((record) => {
    const categoriesMatch = state.filters.categories.length === 0 || state.filters.categories.some((category) => record.categories.includes(category));
    const positionMatch = state.filters.position === 'all' || record.position === state.filters.position;
    const yearMatch = state.filters.year === 'all' || record.year === state.filters.year;
    const sessionMatch = !allowedIds || allowedIds.includes(record.id);
    return sessionMatch && categoriesMatch && positionMatch && yearMatch && recordMatchesQuery(record, state.filters.query);
  }).sort((a, b) => {
    if (state.filters.sort === 'year') return b.year.localeCompare(a.year) || a.title.localeCompare(b.title);
    if (state.filters.sort === 'sensitivity') return sensitivityWeight[b.sensitivity] - sensitivityWeight[a.sensitivity] || a.title.localeCompare(b.title);
    if (state.filters.sort === 'session') return (findSession(a.sessionIds[0])?.name || '').localeCompare(findSession(b.sessionIds[0])?.name || '') || a.title.localeCompare(b.title);
    if (state.filters.sort === 'item') return a.item.localeCompare(b.item) || a.title.localeCompare(b.title);
    return a.title.localeCompare(b.title);
  });
}
function selectSessions() {
  return state.sessions.filter((session) => {
    const typeMatch = state.sessionFilters.type === 'all' || session.type === state.sessionFilters.type;
    const query = state.sessionFilters.query.toLowerCase();
    return typeMatch && (!query || `${session.name} ${session.dateRange} ${session.type}`.toLowerCase().includes(query));
  });
}

function renderResultCard(record) {
  const sessionName = findSession(record.sessionIds[0])?.name || 'Sin sesión';
  return `<article class="result-card ${record.favorite ? 'is-favorite' : ''}"><button class="result-open" data-route="leer" data-id="${record.id}" aria-label="Abrir ${escapeHtml(record.title)}"><span class="result-stripe ${statusClass[record.sensitivity] || ''}" aria-hidden="true"></span><span class="result-body"><h3 class="result-title">${escapeHtml(record.title)}</h3><span class="date-row">${figmaImage('clock', 'clock-icon', 'Fecha de modificación', '◷')}<span>Fecha de ultima modificación: &nbsp;${escapeHtml(record.modifiedDate || '05/10/2025')}</span></span><span class="meta"><span>${escapeHtml(record.item)}</span><span>${escapeHtml(record.group)}</span><span>${record.year}</span><span>Sensibilidad ${escapeHtml(record.sensitivity)}</span><span>${escapeHtml(record.position)}</span><span>${escapeHtml(sessionName)}</span></span></span></button><button class="star ${record.favorite ? 'active' : ''}" data-favorite="${record.id}" aria-label="Favorito">${figmaImage('star', 'star-icon', 'Favorito', record.favorite ? '★' : '☆')}</button></article>`;
}
function renderSortControls() {
  const labels = { name: 'Nombre', sensitivity: 'Sensibilidad', year: 'Año', session: 'Sesión', item: 'Ítem' };
  return `<div class="sort-row">${SORT_OPTIONS.map((sort) => `<button class="sort-box ${state.filters.sort === sort ? 'active' : ''}" data-sort="${sort}"><span>${labels[sort]}</span>${figmaImage('sort', 'sort-icon', 'Ordenar', '↕')}</button>`).join('')}</div>`;
}
function renderRecordList(records) { return records.length ? records.map(renderResultCard).join('') : '<div class="empty-state"><strong>Sin resultados.</strong><span>Ajusta la búsqueda o limpia los filtros para volver al listado base.</span></div>'; }
function renderBiblioteca() {
  const records = selectRecords();
  mount(`<main class="screen page">${renderAppBar()}<section class="layout">${renderFilters()}<div class="main-content"><div class="search-row"><input class="input" data-search placeholder="Buscar resolución, sesión o categoría" value="${escapeHtml(state.filters.query)}" /><button class="primary-button" data-route="registrar">Registrar</button></div><p class="count">${records.length} de ${state.records.length} resultados</p>${renderSortControls()}<div class="result-list" data-results>${renderRecordList(records)}</div></div></section></main>`);
}

function renderField(label, value, name, editable = false, type = 'input') {
  const safeValue = escapeHtml(value || '');
  const control = editable ? (type === 'textarea' ? `<textarea class="textarea" name="${name}">${safeValue}</textarea>` : `<input class="input" name="${name}" value="${safeValue}" />`) : escapeHtml(value || '—');
  return `<div class="detail-grid"><div class="detail-label">${label}</div><div class="detail-value">${control}</div></div>`;
}
function renderNotFound(kind, backRoute) {
  mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large"><strong>${kind} no encontrada.</strong><span>La URL apunta a un identificador que no existe en los datos del prototipo.</span><button class="primary-button" data-route="${backRoute}">Volver</button></div></section></main>`);
}
function emptyRecord() {
  return normalizeRecord({ ...clone(fixtureRecords[0]), id: `res-custom-${Date.now().toString(36)}`, title: 'Escribe el nombre de la resolución aquí...', item: 'ÍTEM', group: 'Nuevo grupo', year: '2025', sensitivity: 'Media', categories: [], position: 'Observa', status: 'Borrador', nomenclature: '', nomenclatureDraft: '', copatronage: 'En evaluación', adoptionType: 'Consenso', misgin: '', didehu: '', observations: '', favorite: false, comments: [], sessionIds: [fallbackSession().id] });
}

function renderSelectField(label, value, name, options, editable) {
  const control = editable
    ? `<select class="select" name="${name}">${options.map((option) => `<option value="${escapeHtml(option)}" ${value === option ? 'selected' : ''}>${escapeHtml(option)}</option>`).join('')}</select>`
    : escapeHtml(value || '-');
  return `<div class="detail-grid"><div class="detail-label">${label}</div><div class="detail-value">${control}</div></div>`;
}

function renderDetailRow(label, value, name, editable = false, type = 'input') {
  const safeValue = escapeHtml(value || '');
  const control = editable ? (type === 'textarea' ? `<textarea class="textarea" name="${name}">${safeValue}</textarea>` : `<input class="input" name="${name}" value="${safeValue}" />`) : escapeHtml(value || '—');
  return `<div class="form-row"><div class="form-label">${label}</div><div class="form-value">${control}</div></div>`;
}

function renderDetailSelect(label, value, name, options, editable) {
  const control = editable
    ? `<select class="select" name="${name}">${options.map((option) => `<option value="${escapeHtml(option)}" ${value === option ? 'selected' : ''}>${escapeHtml(option)}</option>`).join('')}</select>`
    : escapeHtml(value || '—');
  return `<div class="form-row"><div class="form-label">${label}</div><div class="form-value">${control}</div></div>`;
}

function renderSectionTable(title, rows) {
  return `<section class="section-table"><h2>${title}</h2>${rows.join('')}</section>`;
}

function renderSplitCell(value, name, editable = false, type = 'textarea') {
  const safeValue = escapeHtml(value || '');
  if (!editable) return safeValue || '—';
  return type === 'textarea'
    ? `<textarea class="textarea table-textarea" name="${name}">${safeValue}</textarea>`
    : `<input class="input table-input" name="${name}" value="${safeValue}" />`;
}

function renderDualTable(leftTitle, rightTitle, leftContent, rightContent) {
  return `<section class="split-table"><h2>${leftTitle}</h2><h2>${rightTitle}</h2><div class="split-cell">${leftContent}</div><div class="split-cell">${rightContent}</div></section>`;
}

function renderSingleBand(title, content) {
  return `<section class="single-band"><h2>${title}</h2><div class="single-cell">${content}</div></section>`;
}

function detailPage(record, mode = 'read') {
  const editable = mode !== 'read';
  const relatedSession = findSession(record.sessionIds[0]) || fallbackSession();
  const comments = record.comments || [];
  const titleControl = editable ? `<textarea class="textarea title-editor" name="title">${escapeHtml(record.title)}</textarea>` : escapeHtml(record.title);
  const itemControl = editable ? `<input class="input compact-input" name="item" value="${escapeHtml(record.item)}" />` : escapeHtml(record.item);
  const groupControl = editable ? `<input class="input compact-input" name="group" value="${escapeHtml(record.group)}" />` : escapeHtml(record.group);
  const yearControl = editable ? `<select class="select year-select" name="year"><option ${record.year === '2025' ? 'selected' : ''}>2025</option><option ${record.year === '2024' ? 'selected' : ''}>2024</option><option ${record.year === '2023' ? 'selected' : ''}>2023</option></select>` : `<span>${escapeHtml(record.year)}</span>`;
  const observationsContent = renderSplitCell(record.observations, 'observations', editable, 'textarea');
  return `<main class="screen page">${renderAppBar()}<form class="detail-shell mode-${mode}" data-record-form="${mode}" data-id="${record.id}"><article class="detail-card"><div class="detail-head"><div class="detail-title">${titleControl}</div><div class="detail-cell"><span class="cell-label">Ítem</span>${itemControl}</div><div class="detail-cell"><span class="cell-label">Grupo</span>${groupControl}</div></div><div class="detail-body detail-body-open">${renderDetailRow('Composición Core Group', record.composition, 'composition', editable)}${renderDetailRow('Países / etiquetas', record.categories.join(', '), 'categories', editable)}${renderDetailRow('Periodicidad', record.periodicity, 'periodicity', editable)}${renderDetailRow('Resumen Ejecutivo', record.summary, 'summary', editable, 'textarea')}${renderDetailSelect('Posición de Chile', record.position, 'position', ['Copatrocina', 'Observa', 'Negocia'], editable)}</div></article><div class="year-band"><span>Año</span>${yearControl}</div><article class="detail-card detail-card-lower"><div class="detail-body detail-body-open">${renderDetailRow('Sesión', relatedSession?.name || 'Sin sesión', 'session', false)}${renderDetailRow('Nomenclatura', record.nomenclature, 'nomenclature', editable)}${renderDetailRow('Nomenclatura borrador', record.nomenclatureDraft, 'nomenclatureDraft', editable)}${renderDetailSelect('Copatrocinio', record.copatronage, 'copatronage', ['Sí', 'No', 'En evaluación'], editable)}${renderDetailSelect('Tipo de adopción', record.adoptionType, 'adoptionType', ['Consenso', 'Votación', 'Pendiente'], editable)}</div></article>${renderDualTable('MISGIN', 'DIDEHU', renderSplitCell(record.misgin, 'misgin', editable, 'textarea'), renderSplitCell(record.didehu, 'didehu', editable, 'textarea'))}${renderDualTable('OBSERVACIONES', 'OBSERVACIONES', observationsContent, editable ? '<span class="muted-note">Campo visual según Figma</span>' : observationsContent)}${renderSingleBand('OBSERVACIONES ADICIONALES', editable ? '<textarea class="textarea table-textarea" aria-label="Observaciones adicionales"></textarea>' : escapeHtml(comments.length ? `${comments.length} comentario(s) registrados` : 'Sin comentarios adicionales'))}<div class="form-actions">${editable ? '<button class="primary-button" type="submit">Guardar cambios</button>' : `<button class="ghost-button" type="button" data-route="editar" data-id="${record.id}">Editar</button>`}<button class="ghost-button" type="button" data-route="biblioteca">Volver a biblioteca</button></div></form><div class="floating">${mode === 'read' ? `<button class="fab green" data-comment="${record.id}" aria-label="Abrir comentarios">☰</button><button class="fab blue" data-route="editar" data-id="${record.id}" aria-label="Editar resolución">✎</button>` : '<button class="fab red" data-save-form aria-label="Guardar">▣</button>'}</div></main>`;
}
function renderLeer(route) { const record = route.params.id ? findRecord(route.params.id) : fallbackRecord(); return record ? mount(detailPage(record, 'read')) : renderNotFound('Resolución', 'biblioteca'); }
function renderRegistrar() { mount(detailPage(emptyRecord(), 'new')); }
function renderEditar(route) { const record = route.params.id ? findRecord(route.params.id) : fallbackRecord(); return record ? mount(detailPage(record, 'edit')) : renderNotFound('Resolución', 'biblioteca'); }

function renderDetalleSesion(route) {
  const session = route.params.id ? findSession(route.params.id) : fallbackSession();
  if (!session) return renderNotFound('Sesión', 'sesiones');
  const records = selectRecords({ sessionId: session.id });
  mount(`<main class="screen page">${renderAppBar()}<section class="layout">${renderFilters()}<div class="main-content"><div class="search-row"><input class="input" data-search placeholder="Buscar dentro de la sesión" value="${escapeHtml(state.filters.query)}" /><button class="primary-button" data-route="sesiones">Sesiones</button></div><p class="count">${escapeHtml(session.name)} · ${records.length} resoluciones</p>${renderSortControls()}<div class="result-list">${renderRecordList(records)}</div></div></section></main>`);
}

function renderTaskDetail(task) {
  if (!task) return '<div class="task-detail empty-state"><strong>Selecciona una tarea.</strong><span>El panel mostrará resolución, sesión y vencimiento.</span></div>';
  const record = findRecord(task.recordId);
  const session = findSession(task.sessionId);
  return `<aside class="task-detail"><h2>${escapeHtml(task.title)}</h2><p class="meta"><span>${escapeHtml(taskColumnLabel[task.status])}</span><span>Vence ${escapeHtml(task.due)}</span><span>${escapeHtml(task.assignee)}</span></p><p><strong>Resolución:</strong> ${escapeHtml(record?.title || 'No encontrada')}</p><p><strong>Sesión:</strong> ${escapeHtml(session?.name || 'No encontrada')}</p><div class="form-actions"><button class="ghost-button" data-route="leer" data-id="${task.recordId}">Abrir resolución</button><button class="ghost-button" data-route="detalle-sesion" data-id="${task.sessionId}">Abrir sesión</button></div></aside>`;
}

function updateRecordFromForm(form) {
  const data = new FormData(form);
  const mode = form.dataset.recordForm;
  const existing = mode === 'new' ? emptyRecord() : findRecord(form.dataset.id);
  if (!existing) return;
  const updated = normalizeRecord({
    ...existing,
    title: data.get('title')?.trim() || existing.title,
    item: data.get('item')?.trim() || existing.item,
    group: data.get('group')?.trim() || existing.group,
    composition: data.get('composition')?.trim() || existing.composition,
    periodicity: data.get('periodicity')?.trim() || existing.periodicity,
    summary: data.get('summary')?.trim() || existing.summary,
    position: data.get('position')?.trim() || existing.position,
    year: data.get('year') || existing.year,
    nomenclature: data.get('nomenclature')?.trim() || existing.nomenclature,
    nomenclatureDraft: data.get('nomenclatureDraft')?.trim() || '',
    copatronage: data.get('copatronage') || existing.copatronage,
    adoptionType: data.get('adoptionType') || existing.adoptionType,
    misgin: data.get('misgin')?.trim() || '',
    didehu: data.get('didehu')?.trim() || '',
    observations: data.get('observations')?.trim() || '',
    status: data.get('status')?.trim() || existing.status,
    categories: (data.get('categories') || '').split(',').map((category) => category.trim()).filter(Boolean),
  });
  if (mode === 'new') state.records.unshift(updated);
  else state.records = state.records.map((record) => (record.id === updated.id ? updated : record));
  saveState();
  go('leer', { id: updated.id });
  showToast(mode === 'new' ? 'Resolución registrada' : 'Cambios guardados');
}

function renderSessionCard(session) {
  const records = session.recordIds.map(findRecord).filter(Boolean);
  return `<article class="session-accordion ${session.featured}"><button class="session-card" type="button" data-session-toggle="${session.id}"><span><h2 class="session-name">${escapeHtml(session.name)}</h2><span class="meta"><span>${escapeHtml(session.dateRange)}</span><span>${escapeHtml(session.type)}</span><span>${records.length} resoluciones</span></span></span><span class="chevron">v</span></button><div class="session-panel hidden" data-session-panel="${session.id}"><p>${records.length ? 'Resoluciones asociadas a esta sesión:' : 'Sin resoluciones asociadas.'}</p><div class="session-records">${records.map((record) => `<button class="ghost-button" data-route="leer" data-id="${record.id}">${escapeHtml(record.item)} · ${escapeHtml(record.title)}</button>`).join('')}</div><a class="detail-link" href="#${routeTo('detalle-sesion', { id: session.id })}">Abrir detalle de sesión</a></div></article>`;
}

function renderSesiones() {
  const sessions = selectSessions();
  mount(`<main class="screen page">${renderAppBar()}<section class="sessions"><div class="sessions-toolbar"><input class="input" data-session-search placeholder="Buscar sesión" value="${escapeHtml(state.sessionFilters.query)}" /><select class="select" data-session-type><option value="all">Tipo de sesión</option><option ${state.sessionFilters.type === 'Ordinaria' ? 'selected' : ''}>Ordinaria</option><option ${state.sessionFilters.type === 'Especial' ? 'selected' : ''}>Especial</option></select></div><p class="count">${sessions.length} sesiones visibles</p><div class="session-list">${sessions.length ? sessions.map(renderSessionCard).join('') : '<div class="empty-state"><strong>Sin sesiones.</strong><span>Limpia los filtros para restaurar el listado.</span></div>'}</div></section></main>`);
}

function renderStats() {
  const urgentTasks = state.tasks.filter((task) => task.status === 'urgent').length;
  const favorites = state.records.filter((record) => record.favorite).length;
  mount(`<main class="screen page">${renderAppBar()}<section class="sessions stats-view"><h1>Estadísticas</h1><div class="stats-grid"><article class="stat-card"><strong>${state.records.length}</strong><span>Resoluciones</span></article><article class="stat-card"><strong>${state.sessions.length}</strong><span>Sesiones</span></article><article class="stat-card"><strong>${state.tasks.length}</strong><span>Tareas</span></article><article class="stat-card"><strong>${urgentTasks}</strong><span>Tareas urgentes</span></article><article class="stat-card"><strong>${favorites}</strong><span>Favoritos</span></article></div></section></main>`);
}

function renderTaskCard(task) {
  const record = findRecord(task.recordId);
  const session = findSession(task.sessionId);
  return `<article class="task-card ${task.id === parseRoute().params.id ? 'active' : ''}" draggable="true"><button class="task-open" data-route="tareas" data-id="${task.id}"><div class="mini-bar" style="background:${taskColumnColor[task.status]}"></div><p class="task-title">${escapeHtml(task.title)}</p><span class="task-context">${escapeHtml(record?.item || 'Sin resolución')} · ${escapeHtml(session?.name || 'Sin sesión')}</span><div class="task-footer"><span class="due">${escapeHtml(task.due)}</span><span class="assignee">${escapeHtml(task.assignee)}</span></div></button></article>`;
}

function renderTareas(route) {
  const selectedTask = route.params.id ? findTask(route.params.id) : null;
  if (route.params.id && !selectedTask) return renderNotFound('Tarea', 'tareas');
  mount(`<main class="screen page">${renderAppBar()}<section class="kanban"><div class="kanban-head"><h1>Tareas</h1><button class="primary-button" data-add-task type="button">Añade una tarea</button></div><div class="board-shell"><div class="board">${Object.keys(taskColumnLabel).map((column) => `<div class="column" data-task-column="${column}"><h2>${taskColumnLabel[column]}</h2>${state.tasks.filter((task) => task.status === column).map(renderTaskCard).join('')}</div>`).join('')}</div>${renderTaskDetail(selectedTask)}</div></section></main>`);
}

function openCommentsDrawer(recordId) {
  const record = findRecord(recordId);
  if (!record) return;
  document.querySelector('.comments-backdrop')?.remove();
  const drawer = document.createElement('div');
  drawer.className = 'comments-backdrop';
  drawer.innerHTML = `<aside class="comments-drawer"><div class="drawer-head"><strong>Comentarios</strong><button class="ghost-button drawer-close" type="button" data-comments-close>Cerrar</button></div><p class="comment-record">${escapeHtml(record.title)}</p><div class="comments-list">${record.comments.length ? record.comments.map((comment, index) => `<article class="comment-card"><strong>Comentario ${index + 1}</strong><p>${escapeHtml(comment)}</p></article>`).join('') : '<div class="empty-state">Sin comentarios. Escribí la primera observación para esta ficha.</div>'}</div><form class="comment-form" data-comment-form="${record.id}"><textarea class="textarea" name="comment" placeholder="Nueva observación"></textarea><button class="primary-button" type="submit">Agregar</button></form></aside>`;
  document.body.appendChild(drawer);
  drawer.querySelector('[data-comments-close]')?.addEventListener('click', () => drawer.remove());
  drawer.addEventListener('click', (event) => { if (event.target === drawer) drawer.remove(); });
  drawer.querySelector('[data-comment-form]')?.addEventListener('submit', (event) => {
    event.preventDefault();
    const text = new FormData(event.currentTarget).get('comment')?.trim();
    if (!text) return;
    record.comments = [...(record.comments || []), text];
    saveState();
    drawer.remove();
    openCommentsDrawer(record.id);
  });
}
function handleRouteClick(element) { const params = element.dataset.id ? { id: element.dataset.id } : {}; go(element.dataset.route, params); }
function renderAndFocus(selector) { render(); const field = document.querySelector(selector); field?.focus(); if (field?.setSelectionRange) field.setSelectionRange(field.value.length, field.value.length); }

function bindCommonActions() {
  document.querySelectorAll('[data-route]').forEach((el) => el.addEventListener('click', () => handleRouteClick(el)));
  document.querySelectorAll('[data-sort]').forEach((el) => el.addEventListener('click', () => { state.filters.sort = el.dataset.sort; saveState(); render(); }));
  document.querySelectorAll('[data-filter-chip]').forEach((el) => el.addEventListener('click', () => { const chip = el.dataset.filterChip; state.filters.categories = state.filters.categories.includes(chip) ? state.filters.categories.filter((item) => item !== chip) : [...state.filters.categories, chip]; saveState(); render(); }));
  document.querySelectorAll('[data-favorite]').forEach((el) => el.addEventListener('click', () => { const record = findRecord(el.dataset.favorite); if (!record) return; record.favorite = !record.favorite; saveState(); render(); }));
  document.querySelector('[data-filter-position]')?.addEventListener('change', (event) => { state.filters.position = event.target.value; saveState(); render(); });
  document.querySelector('[data-filter-year]')?.addEventListener('change', (event) => { state.filters.year = event.target.value; saveState(); render(); });
  document.querySelector('[data-search]')?.addEventListener('input', (event) => { state.filters.query = event.target.value; saveState(); renderAndFocus('[data-search]'); });
  document.querySelector('[data-clear-filters]')?.addEventListener('click', () => { state.filters = defaultState().filters; saveState(); render(); });
  document.querySelector('[data-reset-prototype]')?.addEventListener('click', resetPrototypeState);
  document.querySelector('[data-session-search]')?.addEventListener('input', (event) => { state.sessionFilters.query = event.target.value; saveState(); renderAndFocus('[data-session-search]'); });
  document.querySelector('[data-session-type]')?.addEventListener('change', (event) => { state.sessionFilters.type = event.target.value; saveState(); render(); });
  document.querySelector('[data-login]')?.addEventListener('submit', (event) => { event.preventDefault(); go('biblioteca'); });
  document.querySelector('[data-record-form]')?.addEventListener('submit', (event) => { event.preventDefault(); updateRecordFromForm(event.currentTarget); });
  document.querySelector('[data-save-form]')?.addEventListener('click', () => document.querySelector('[data-record-form]')?.requestSubmit());
  document.querySelectorAll('[data-comment]').forEach((el) => el.addEventListener('click', () => openCommentsDrawer(el.dataset.comment)));
  document.querySelector('[data-drawer-open]')?.addEventListener('click', () => document.querySelector('[data-drawer-backdrop]')?.classList.remove('hidden'));
  document.querySelector('[data-drawer-close]')?.addEventListener('click', () => document.querySelector('[data-drawer-backdrop]')?.classList.add('hidden'));
  document.querySelector('[data-drawer-backdrop]')?.addEventListener('click', (event) => { if (event.target.matches('[data-drawer-backdrop]')) event.currentTarget.classList.add('hidden'); });
  document.querySelector('[data-notifications]')?.addEventListener('click', (event) => { event.stopPropagation(); const popover = document.querySelector('[data-notification-popover]'); popover?.classList.toggle('hidden'); if (!popover?.classList.contains('hidden')) window.setTimeout(() => document.addEventListener('click', (outsideEvent) => { if (!outsideEvent.target.closest('[data-notification-popover]')) popover.classList.add('hidden'); }, { once: true }), 0); });
  document.querySelectorAll('[data-session-toggle]').forEach((el) => el.addEventListener('click', () => document.querySelector(`[data-session-panel="${el.dataset.sessionToggle}"]`)?.classList.toggle('hidden')));
  document.querySelector('[data-add-task]')?.addEventListener('click', () => {
    const task = { id: `task-custom-${Date.now().toString(36)}`, title: 'Nueva tarea pendiente', status: 'todo', due: 'Sin fecha', assignee: 'JN', recordId: fallbackRecord().id, sessionId: fallbackSession().id };
    state.tasks.unshift(task);
    saveState();
    go('tareas', { id: task.id });
  });
  document.querySelectorAll('[data-task-column]').forEach((column) => {
    column.addEventListener('dragover', () => column.classList.add('drag-over'));
    column.addEventListener('dragleave', () => column.classList.remove('drag-over'));
  });
}
function showToast(message) { document.querySelector('.toast')?.remove(); const toast = document.createElement('div'); toast.className = 'toast'; toast.textContent = message; document.body.appendChild(toast); window.setTimeout(() => toast.remove(), 1800); }

const routes = { login: renderLogin, biblioteca: renderBiblioteca, leer: renderLeer, registrar: renderRegistrar, editar: renderEditar, sesiones: renderSesiones, 'detalle-sesion': renderDetalleSesion, tareas: renderTareas, stats: renderStats };
let lastRouteKey = '';
function render() {
  document.querySelector('.comments-backdrop')?.remove();
  const route = parseRoute();
  const routeKey = routeTo(route.name, route.params);
  const changedRoute = routeKey !== lastRouteKey;
  (routes[route.name] || routes.login)(route);
  if (changedRoute) window.scrollTo(0, 0);
  lastRouteKey = routeKey;
}
window.addEventListener('hashchange', render);
render();
