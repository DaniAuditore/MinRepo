const app = document.querySelector('#app');

// -----------------------------------------------------------------------------
// Static prototype configuration
// -----------------------------------------------------------------------------
// The app intentionally runs without a build step or backend. Data, RBAC and
// workflow evidence are simulated in localStorage so evaluators can exercise the
// required RF/RNF flows in a browser-only demo.

const STORAGE_VERSION = 1;
const STORAGE_KEY = 'minrepo:hazlo:v1';

const CATEGORY_OPTIONS = ['Cambio Climático', 'NNA', 'LGBTQ+', 'Pueblos Indígenas', 'PCD', 'Tortura'];
const POSITION_VALUES = ['Core Group', 'Copatrocinio', 'Apoyo simple', 'En Contra', 'Abstención'];
const POSITION_OPTIONS = ['all', ...POSITION_VALUES];
const SORT_OPTIONS = ['name', 'sensitivity', 'year', 'session', 'item'];

const ROLES = {
  director: { name: 'José Nesvara Vidal', label: 'Director DIDEHU', level: 'Nivel 1 - Administrador', initials: 'JN' },
  funcionario: { name: 'Carlos Riquelme', label: 'Funcionario DESIM', level: 'Nivel 2 - Operativo', initials: 'CR' },
  practicante_acade: { name: 'Sofía Valenzuela', label: 'Practicante ACADE', level: 'Nivel 3 - Apoyo', initials: 'SV' },
  practicante_pregrado: { name: 'Martín Rojas', label: 'Practicante Pregrado', level: 'Nivel 4 - Digitador', initials: 'MR' }
};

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
    position: 'Core Group',
    status: 'En revisión',
    modifiedDate: '05/10/2025',
    nomenclature: 'A/HRC/58/L.12',
    nomenclatureDraft: 'A/HRC/58/L.12/Rev.1',
    copatronage: 'Sí',
    voto: '',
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
    position: 'Apoyo simple',
    status: 'Negociación',
    modifiedDate: '05/10/2025',
    nomenclature: 'A/HRC/57/L.07',
    nomenclatureDraft: 'A/HRC/57/L.07/Draft',
    copatronage: 'En evaluación',
    voto: '',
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
    position: 'Copatrocinio',
    status: 'Archivada',
    modifiedDate: '05/10/2025',
    nomenclature: 'A/HRC/55/L.21',
    nomenclatureDraft: '',
    copatronage: 'No',
    voto: '',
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

// -----------------------------------------------------------------------------
// State management helpers
// -----------------------------------------------------------------------------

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
function normalizePosition(position) {
  const legacyPositions = { Copatrocina: 'Copatrocinio', Observa: 'Apoyo simple', Negocia: 'Core Group' };
  return legacyPositions[position] || (POSITION_VALUES.includes(position) ? position : 'Apoyo simple');
}
function normalizeRecord(record) {
  return {
    ...record,
    categories: Array.isArray(record.categories) ? record.categories : [],
    comments: Array.isArray(record.comments) ? record.comments : [],
    sessionIds: Array.isArray(record.sessionIds) && record.sessionIds.length ? record.sessionIds : [fixtureSessions[0]?.id].filter(Boolean),
    nomenclatureDraft: record.nomenclatureDraft || '',
    copatronage: record.copatronage || 'En evaluación',
    adoptionType: record.adoptionType || record.adoption || 'Consenso',
    voto: record.voto || '',
    misgin: record.misgin || '',
    didehu: record.didehu || '',
    observations: record.observations || record.observacionesAdicionales || '',
    position: normalizePosition(record.position),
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
    currentRole: 'director',
    auditLogs: [
      { id: 'log-1', recordId: 'res-hrc-58-l12', timestamp: '05/10/2025 10:15', user: 'José Nesvara Vidal (Director DIDEHU)', action: 'Creación de ficha', stateTransition: '— -> Borrador' },
      { id: 'log-2', recordId: 'res-hrc-58-l12', timestamp: '05/10/2025 11:30', user: 'Carlos Riquelme (Funcionario DESIM)', action: 'Envío a revisión', stateTransition: 'Borrador -> En revisión' }
    ],
  };
}
function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return defaultState();
    const parsed = JSON.parse(raw);
    if (!parsed || parsed.version !== STORAGE_VERSION) return defaultState();
    const fresh = defaultState();
    return {
      ...fresh,
      ...parsed,
      records: (parsed.records || fresh.records).map(normalizeRecord),
      filters: { ...fresh.filters, ...(parsed.filters || {}) },
      sessionFilters: { ...fresh.sessionFilters, ...(parsed.sessionFilters || {}) },
      currentRole: parsed.currentRole || fresh.currentRole,
      auditLogs: parsed.auditLogs || fresh.auditLogs,
    };
  } catch (error) {
    console.warn('Prototype storage ignored:', error);
    return defaultState();
  }
}

let state = loadState();
function saveState() { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }

// Audit entries provide visible RNF evidence for traceability. They are not a
// security boundary; this remains a frontend prototype.
function addAuditLog(recordId, action, stateTransition) {
  const currentRole = state.currentRole || 'director';
  const roleDetails = ROLES[currentRole];
  const now = new Date();
  const timestamp = `${String(now.getDate()).padStart(2, '0')}/${String(now.getMonth() + 1).padStart(2, '0')}/${now.getFullYear()} ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
  
  const log = {
    id: `log-custom-${Date.now().toString(36)}`,
    recordId,
    timestamp,
    user: `${roleDetails.name} (${roleDetails.label})`,
    action,
    stateTransition
  };
  state.auditLogs = state.auditLogs || [];
  state.auditLogs.unshift(log);
  saveState();
}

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
function canEditRecord(record) {
  const currentRole = state.currentRole || 'director';
  if (!record || currentRole === 'practicante_pregrado') return false;
  if (currentRole === 'practicante_acade' && record.sensitivity === 'Alta') return false;
  return record.status !== 'Certificada';
}
function recordRestrictionMessage(record) {
  const currentRole = state.currentRole || 'director';
  if (!record) return '';
  if (currentRole === 'practicante_pregrado') return 'El rol Practicante Pregrado sólo consulta fichas de baja sensibilidad y no registra ni edita resoluciones.';
  if (currentRole === 'practicante_acade' && record.sensitivity === 'Alta') return 'Practicante ACADE puede apoyar fichas de sensibilidad media o baja; las fichas de sensibilidad alta quedan reservadas a roles superiores.';
  if (record.status === 'Certificada') return 'La ficha está certificada: se mantiene visible para consulta, pero queda inmovilizada para edición ordinaria.';
  return '';
}
function figmaImage(name, className, alt, fallback = '') {
  return `<span class="${className} figma-asset-wrap"><span class="asset-fallback">${fallback}</span><img src="${FIGMA_ASSETS[name]}" alt="${escapeHtml(alt)}" onload="this.parentElement.classList.add('asset-loaded')" onerror="this.remove()" /></span>`;
}

function renderAppBar() {
  const currentRole = state.currentRole || 'director';
  const roleDetails = ROLES[currentRole] || ROLES.director;
  
  return `<header class="topbar">
    <div class="brand">
      <button class="menu-button image-button" data-drawer-open aria-label="Abrir menú de navegación">${figmaImage('menu', 'menu-asset', 'Menú', '<span class="text-icon">Menú</span>')}</button>
      ${figmaImage('wordmark', 'brand-logo', 'Ministerio de Relaciones Exteriores', '<span class="logo-mark">GOB</span><span class="brand-text">Ministerio de Relaciones Exteriores<br />Subsecretaría de Relaciones Exteriores</span>')}
    </div>
    <nav class="top-actions" aria-label="Navegación principal">
      <button class="icon-button image-button" data-notifications title="Notificaciones">${figmaImage('notification', 'top-icon', 'Notificaciones', '<span class="text-icon">N</span>')}</button>
      <button class="icon-button image-button" data-route="tareas" title="Tareas">${figmaImage('document', 'top-icon', 'Tareas', '<span class="text-icon">T</span>')}</button>
      <div class="user-card">
        <span class="avatar">${figmaImage('avatar', 'avatar-asset', roleDetails.name, roleDetails.initials)}</span>
        <span class="user-copy">
          <strong>${roleDetails.name}</strong>
          <button class="logout-button" data-route="login" type="button">Cerrar sesión ${figmaImage('logout', 'logout-icon', 'Cerrar sesión', '<span class="text-icon">Salir</span>')}</button>
        </span>
      </div>
    </nav>
  </header>
  <div class="notification-popover hidden" data-notification-popover>
    <strong>Notificaciones</strong>
    <p>2 fichas requieren revisión antes de la próxima sesión.</p>
    <p>Hay ${state.tasks.filter((task) => task.status === 'urgent').length} tareas urgentes pendientes.</p>
  </div>
  ${renderNavDrawer()}`;
}

// The role switcher lives in the drawer instead of the topbar/login so the demo
// can prove RBAC without breaking Figma Beta visual fidelity on core screens.
function renderNavDrawer() {
  const route = parseRoute().name;
  const currentRole = state.currentRole || 'director';
  const roleOptions = Object.keys(ROLES).map(key => `<option value="${key}" ${currentRole === key ? 'selected' : ''}>${ROLES[key].label}</option>`).join('');
  
  const items = [
    ['biblioteca', 'Biblioteca', 'B']
  ];
  
  if (currentRole !== 'practicante_pregrado') {
    items.push(['registrar', 'Añadir resolución', '+']);
  }
  
  items.push(['sesiones', 'Sesiones', 'S']);
  
  if (currentRole === 'director') {
    items.push(['stats', 'Estadísticas', '%']);
  }
  
  return `<div class="drawer-backdrop hidden" data-drawer-backdrop><aside class="nav-drawer" aria-label="Menú lateral"><nav>${items.map(([target, label, icon]) => `<button class="drawer-link ${route === target ? 'active' : ''}" data-route="${target}"><span class="drawer-icon" aria-hidden="true">${icon}</span><span>${label}</span></button>`).join('')}</nav><div class="drawer-demo-role"><span class="drawer-demo-label">Modo demo RBAC</span><select class="select app-role-select" data-role-switcher aria-label="Cambiar rol de usuario">${roleOptions}</select><p class="drawer-demo-help">Permite revisar cómo cambian permisos, visibilidad y acciones según el rol seleccionado.</p></div></aside></div>`;
}

function renderLogin() {
  mount(`<main class="screen login-screen">
    <section class="login-main">
      <form class="login-card" data-login>
        ${figmaImage('loginLogo', 'login-logo', 'Gobierno de Chile', '<span class="logo-mark">GOB</span>')}
        <h1 class="login-title">REPOSITORIO DIGITAL</h1>
        <label class="field sr-label">Usuario<input class="input" name="user" autocomplete="username" placeholder="Usuario" value="jose.nesvara" /></label>
        <label class="field sr-label">Contraseña<input class="input" name="password" type="password" autocomplete="current-password" placeholder="Contraseña" value="••••••••" /></label>
        <button class="primary-button login-submit" type="submit">Ingresar</button>
      </form>
    </section>
  </main>`);
}


function renderFilters() {
  const years = [...new Set(state.records.map((record) => record.year))].sort((a, b) => b.localeCompare(a));
  return `<aside class="filters"><h2>Categorías</h2><div class="chips" aria-label="Filtros de categoría">${CATEGORY_OPTIONS.map((chip) => `<button class="chip ${state.filters.categories.includes(chip) ? 'active' : ''}" data-filter-chip="${escapeHtml(chip)}">${escapeHtml(chip)}</button>`).join('')}<button class="chip add-chip" type="button" aria-label="Agregar categoría">${figmaImage('plus', 'chip-plus', 'Agregar categoría', '+')}</button></div><p class="filter-label">Posición de Chile</p><select class="select" data-filter-position>${POSITION_OPTIONS.map((position) => `<option value="${position}" ${state.filters.position === position ? 'selected' : ''}>${position === 'all' ? 'Todas las posiciones' : position}</option>`).join('')}</select><p class="filter-label">Año</p><select class="select" data-filter-year><option value="all" ${state.filters.year === 'all' ? 'selected' : ''}>Todos los años</option>${years.map((year) => `<option value="${year}" ${state.filters.year === year ? 'selected' : ''}>${year}</option>`).join('')}</select><button class="ghost-button" data-clear-filters>Limpiar filtros</button><button class="ghost-button danger" data-reset-prototype>Reiniciar prototipo</button></aside>`;
}

function recordMatchesQuery(record, query) {
  if (!query) return true;
  const sessionNames = (record.sessionIds || []).map((id) => findSession(id)?.name).filter(Boolean);
  const haystack = [record.title, record.item, record.group, record.year, record.sensitivity, record.position, record.nomenclature, ...sessionNames, ...record.categories].join(' ').toLowerCase();
  return haystack.includes(query.toLowerCase());
}

function getSearchSuggestions(query) {
  const term = query.trim().toLowerCase();
  if (!term) return [];
  const suggestions = [];
  const seen = new Set();

  selectRecords().forEach((record) => {
    const sessionNames = (record.sessionIds || []).map((id) => findSession(id)?.name).filter(Boolean);
    [record.title, record.item, record.group, record.year, ...sessionNames, record.sensitivity, record.position, ...record.categories]
      .filter(Boolean)
      .forEach((value) => {
        const label = String(value);
        const key = `${record.id}:${label.toLowerCase()}`;
        if (!seen.has(key) && label.toLowerCase().includes(term)) {
          seen.add(key);
          suggestions.push({ label, recordId: record.id, title: record.title });
        }
      });
  });

  return suggestions.slice(0, 6);
}

function renderSearchSuggestions() {
  const query = state.filters.query.trim();
  if (!query) return '';
  const suggestions = getSearchSuggestions(query);
  if (!suggestions.length) return '';
  return `<div class="search-suggestions" role="listbox" aria-label="Sugerencias de búsqueda">${suggestions.map((suggestion) => `<button class="suggestion-item" type="button" data-suggestion-record="${escapeHtml(suggestion.recordId)}"><strong>${escapeHtml(suggestion.label)}</strong><span>${escapeHtml(suggestion.title)}</span></button>`).join('')}</div>`;
}

function selectRecords({ sessionId } = {}) {
  const session = sessionId ? findSession(sessionId) : null;
  const allowedIds = session ? session.recordIds : null;
  const currentRole = state.currentRole || 'director';
  
  return state.records.filter((record) => {
    // Principle of Minimum Privilege: Pregrado can only see Low Sensitivity (Baja)
    if (currentRole === 'practicante_pregrado' && record.sensitivity !== 'Baja') {
      return false;
    }
    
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

// -----------------------------------------------------------------------------
// RF-01: search/list/detail rendering
// -----------------------------------------------------------------------------

function renderResultCard(record) {
  const sessionName = findSession(record.sessionIds[0])?.name || 'Sin sesión';
  return `<article class="result-card ${record.favorite ? 'is-favorite' : ''}"><button class="result-open" data-route="leer" data-id="${record.id}" aria-label="Abrir ${escapeHtml(record.title)}"><span class="result-stripe ${statusClass[record.sensitivity] || ''}" aria-hidden="true"></span><span class="result-body"><h3 class="result-title">${escapeHtml(record.title)}</h3><span class="date-row">${figmaImage('clock', 'clock-icon', 'Fecha de modificación', '<span class="text-icon">Fecha</span>')}<span>Fecha de última modificación: &nbsp;${escapeHtml(record.modifiedDate || '05/10/2025')}</span></span><span class="meta"><span>${escapeHtml(record.item)}</span><span>${escapeHtml(record.group)}</span><span>${record.year}</span><span>Sensibilidad ${escapeHtml(record.sensitivity)}</span><span>${escapeHtml(record.position)}</span><span>${escapeHtml(sessionName)}</span></span></span></button><button class="star ${record.favorite ? 'active' : ''}" data-favorite="${record.id}" aria-label="Favorito">${figmaImage('star', 'star-icon', 'Favorito', record.favorite ? '<span class="favorite-mark active" aria-hidden="true"></span>' : '<span class="favorite-mark" aria-hidden="true"></span>')}</button></article>`;
}
function renderSortControls() {
  const labels = { name: 'Nombre', sensitivity: 'Sensibilidad', year: 'Año', session: 'Sesión', item: 'Ítem' };
  return `<div class="sort-row">${SORT_OPTIONS.map((sort) => `<button class="sort-box ${state.filters.sort === sort ? 'active' : ''}" data-sort="${sort}"><span>${labels[sort]}</span>${figmaImage('sort', 'sort-icon', 'Ordenar', '<span class="text-icon">Orden</span>')}</button>`).join('')}</div>`;
}
function renderRecordList(records) { return records.length ? records.map(renderResultCard).join('') : '<div class="empty-state"><strong>Sin resultados.</strong><span>Ajusta la búsqueda o limpia los filtros para volver al listado base.</span></div>'; }
function renderBiblioteca() {
  const records = selectRecords();
  const currentRole = state.currentRole || 'director';
  const registrarButton = currentRole !== 'practicante_pregrado' ? '<button class="primary-button" data-route="registrar">Registrar</button>' : '';
  mount(`<main class="screen page">${renderAppBar()}<section class="layout">${renderFilters()}<div class="main-content"><div class="search-row"><div class="search-box"><input class="input" data-search placeholder="Buscar resolución, sesión o categoría" value="${escapeHtml(state.filters.query)}" />${renderSearchSuggestions()}</div>${registrarButton}</div><p class="count">${records.length} de ${state.records.length} resultados</p>${renderSortControls()}<div class="result-list" data-results>${renderRecordList(records)}</div></div></section></main>`);
}

// -----------------------------------------------------------------------------
// RF-02/RF-03: ficha form, audit evidence and certification workflow
// -----------------------------------------------------------------------------

function renderField(label, value, name, editable = false, type = 'input') {
  const safeValue = escapeHtml(value || '');
  const control = editable ? (type === 'textarea' ? `<textarea class="textarea" name="${name}">${safeValue}</textarea>` : `<input class="input" name="${name}" value="${safeValue}" />`) : escapeHtml(value || '—');
  return `<div class="detail-grid"><div class="detail-label">${label}</div><div class="detail-value">${control}</div></div>`;
}
function renderNotFound(kind, backRoute) {
  mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large"><strong>${kind} no encontrada.</strong><span>La URL apunta a un identificador que no existe en los datos del prototipo.</span><button class="primary-button" data-route="${backRoute}">Volver</button></div></section></main>`);
}
function emptyRecord() {
  return normalizeRecord({ ...clone(fixtureRecords[0]), id: `res-custom-${Date.now().toString(36)}`, title: 'Escribe el nombre de la resolución aquí...', item: 'ÍTEM', group: 'Nuevo grupo', year: '2025', sensitivity: 'Media', categories: [], position: 'Apoyo simple', status: 'Borrador', nomenclature: '', nomenclatureDraft: '', copatronage: 'En evaluación', adoptionType: 'Consenso', misgin: '', didehu: '', observations: '', favorite: false, comments: [], sessionIds: [fallbackSession().id] });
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
  const titleControl = editable ? `<textarea class="textarea title-editor" name="title" id="form-title-input" placeholder="Nombre de la resolución">${escapeHtml(record.title)}</textarea><span class="error-msg" id="title-error" style="color:var(--red); font-size:14px; margin-top:4px; font-weight:700; display:none;">El nombre de la resolución es obligatorio.</span>` : escapeHtml(record.title);
  const itemControl = editable ? `<input class="input compact-input" name="item" value="${escapeHtml(record.item)}" />` : escapeHtml(record.item);
  const groupControl = editable ? `<input class="input compact-input" name="group" value="${escapeHtml(record.group)}" />` : escapeHtml(record.group);
  const yearControl = editable ? `<select class="select year-select" name="year"><option ${record.year === '2025' ? 'selected' : ''}>2025</option><option ${record.year === '2024' ? 'selected' : ''}>2024</option><option ${record.year === '2023' ? 'selected' : ''}>2023</option></select>` : `<span>${escapeHtml(record.year)}</span>`;
  const observationsContent = renderSplitCell(record.observations, 'observations', editable, 'textarea');
  
  // Status Banner
  let statusBanner = '';
  if (record.status === 'Certificada') {
    statusBanner = `<div class="status-banner banner-green"><span class="status-dot" aria-hidden="true"></span><span>Ficha certificada e inmovilizada por Dirección DIDEHU</span></div>`;
  } else if (record.status === 'En revisión') {
    statusBanner = `<div class="status-banner banner-purple"><span class="status-dot" aria-hidden="true"></span><span>Pendiente de revisión: enviada a validación de jefatura</span></div>`;
  } else if (record.status === 'Rechazada') {
    statusBanner = `<div class="status-banner banner-red"><span class="status-dot" aria-hidden="true"></span><span>Rechazada por Dirección: requiere corrección</span></div>`;
  } else {
    statusBanner = `<div class="status-banner banner-gray"><span class="status-dot" aria-hidden="true"></span><span>Borrador: ficha editable según permisos del rol</span></div>`;
  }
  
  // Voto de Chile field (Matriz C/E/D smart logic: visible always, enabled only if adoptionType === 'Votación')
  const adoptionTypeSelect = renderDetailSelect('Tipo de adopción', record.adoptionType, 'adoptionType', ['Consenso', 'Votación', 'Pendiente'], editable);
  const voteDisabled = editable && record.adoptionType !== 'Votación';
  const voteOptions = ['—', 'A favor', 'En contra', 'Abstención'];
  const votoControl = editable
    ? `<div class="form-row"><div class="form-label">Voto de Chile</div><div class="form-value"><select class="select" name="voto" ${voteDisabled ? 'disabled aria-disabled="true"' : ''}>${voteOptions.map((option) => `<option value="${escapeHtml(option)}" ${(record.voto || '—') === option ? 'selected' : ''}>${escapeHtml(option)}</option>`).join('')}</select><span class="field-hint">Se habilita sólo cuando el tipo de adopción es “Votación”.</span></div></div>`
    : renderDetailSelect('Voto de Chile', record.voto || '—', 'voto', voteOptions, false);

  // Audit section
  const recordLogs = (state.auditLogs || []).filter(log => log.recordId === record.id);
  const auditSection = `
    <section class="single-band audit-log-section" style="margin-top: 24px; border: 2px solid var(--navy-2); background:var(--white);">
      <h2 style="margin: 0; min-height: 44px; display: grid; place-items: center; background: var(--navy-2); color: var(--white); font-size: 20px; font-weight: 900; text-transform: uppercase;">Bitácora de Auditoría (Trazabilidad)</h2>
      <div class="single-cell" style="padding: 20px 32px; background:var(--white); color:var(--navy-2);">
        ${recordLogs.length ? `
          <table class="audit-table" style="width:100%; border-collapse:collapse; font-size:14px; text-align:left;">
            <thead>
              <tr style="border-bottom: 2px solid var(--navy-2); color: var(--muted); font-weight:700;">
                <th style="padding:8px; font-weight:900;">Fecha/Hora</th>
                <th style="padding:8px; font-weight:900;">Usuario / Rol</th>
                <th style="padding:8px; font-weight:900;">Acción</th>
                <th style="padding:8px; font-weight:900;">Transición de Estado</th>
              </tr>
            </thead>
            <tbody>
              ${recordLogs.map(log => `
                <tr style="border-bottom: 1px solid rgba(42, 69, 94, 0.15);">
                  <td style="padding:8px; white-space:nowrap; color:var(--navy-2); font-weight:700;">${escapeHtml(log.timestamp)}</td>
                  <td style="padding:8px; color:var(--navy-2);">${escapeHtml(log.user)}</td>
                  <td style="padding:8px; color:var(--navy-2);">${escapeHtml(log.action)}</td>
                  <td style="padding:8px; font-family:monospace; color:var(--navy-2); font-weight:700;">${escapeHtml(log.stateTransition)}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        ` : '<p class="muted-note" style="margin:0;">Sin registros de auditoría registrados.</p>'}
      </div>
    </section>
  `;

  // Workflow buttons
  const currentRole = state.currentRole || 'director';
  let actionButtons = '';
  if (editable) {
    actionButtons = `<button class="primary-button" type="submit" id="form-save-btn">Guardar cambios</button>`;
  } else {
    // Read mode
    if (record.status !== 'Certificada') {
      if (canEditRecord(record)) {
        actionButtons += `<button class="ghost-button" type="button" data-route="editar" data-id="${record.id}">Editar</button>`;
      }
      
      // Funcionario / ACADE workflow
      if ((currentRole === 'funcionario' || (currentRole === 'practicante_acade' && record.sensitivity !== 'Alta')) && (record.status === 'Borrador' || record.status === 'Editable' || record.status === 'Rechazada' || !record.status)) {
        actionButtons += `<button class="primary-button purple-btn" type="button" data-workflow-action="enviar_revision" data-id="${record.id}">Enviar a revisión</button>`;
      }
      
      // Director DIDEHU workflow
      if (currentRole === 'director') {
        if (record.status === 'En revisión') {
          actionButtons += `<button class="primary-button green-btn" type="button" data-workflow-action="certificar" data-id="${record.id}">Certificar e Inmovilizar</button>`;
          actionButtons += `<button class="primary-button red-btn" type="button" data-workflow-action="rechazar" data-id="${record.id}">Rechazar ficha</button>`;
        } else {
          actionButtons += `<button class="primary-button green-btn" type="button" data-workflow-action="certificar" data-id="${record.id}">Certificar e Inmovilizar</button>`;
        }
      }
    }
  }

  const restrictionMessage = !editable ? recordRestrictionMessage(record) : '';
  const restrictionNotice = restrictionMessage ? `<div class="permission-note">${escapeHtml(restrictionMessage)}</div>` : '';
  const commentSectionContent = comments.length 
    ? comments.map((c, i) => `<div class="comment-item" style="border-bottom:1px solid rgba(0,0,0,0.1); padding:8px 0;"><strong>Obs ${i+1}:</strong> ${escapeHtml(c)}</div>`).join('')
    : 'Sin comentarios adicionales';

  return `<main class="screen page">
    ${renderAppBar()}
    <form class="detail-shell mode-${mode}" data-record-form="${mode}" data-id="${record.id}">
      ${statusBanner}
      <article class="detail-card" style="margin-top: 14px;">
        <div class="detail-head">
          <div class="detail-title">${titleControl}</div>
          <div class="detail-cell"><span class="cell-label">Ítem</span>${itemControl}</div>
          <div class="detail-cell"><span class="cell-label">Grupo</span>${groupControl}</div>
        </div>
        <div class="detail-body detail-body-open">
          ${renderDetailRow('Composición Core Group', record.composition, 'composition', editable)}
          ${renderDetailRow('Países / etiquetas', record.categories.join(', '), 'categories', editable)}
          ${renderDetailRow('Periodicidad', record.periodicity, 'periodicity', editable)}
          ${renderDetailRow('Resumen Ejecutivo', record.summary, 'summary', editable, 'textarea')}
          ${renderDetailSelect('Posición de Chile', record.position, 'position', POSITION_VALUES, editable)}
        </div>
      </article>
      
      <div class="year-band"><span>Año</span>${yearControl}</div>
      
      <article class="detail-card detail-card-lower">
        <div class="detail-body detail-body-open">
          ${renderDetailRow('Sesión', relatedSession?.name || 'Sin sesión', 'session', false)}
          ${renderDetailRow('Nomenclatura', record.nomenclature, 'nomenclature', editable)}
          ${renderDetailRow('Nomenclatura borrador', record.nomenclatureDraft, 'nomenclatureDraft', editable)}
          ${renderDetailSelect('Copatrocinio', record.copatronage, 'copatronage', ['Sí', 'No', 'En evaluación'], editable)}
          ${adoptionTypeSelect}
          ${votoControl}
        </div>
      </article>
      
      ${renderDualTable('MISGIN', 'DIDEHU', renderSplitCell(record.misgin, 'misgin', editable, 'textarea'), renderSplitCell(record.didehu, 'didehu', editable, 'textarea'))}
      ${renderDualTable('OBSERVACIONES DE LA NEGOCIACIÓN', 'OBSERVACIONES DE LA NEGOCIACIÓN', observationsContent, editable ? '<span class="muted-note">Campo visual según Figma</span>' : observationsContent)}
      ${renderSingleBand('OBSERVACIONES ADICIONALES (COMENTARIOS)', editable ? '<textarea class="textarea table-textarea" aria-label="Observaciones adicionales" disabled placeholder="Usar cajón de comentarios flotante"></textarea><span class="muted-note" style="font-size:13px; display:block; padding:10px;">Para añadir comentarios o revisiones, use el cajón flotante de comentarios (círculo verde).</span>' : commentSectionContent)}
      
      ${auditSection}
      
      <div class="form-actions">
        ${restrictionNotice}
        ${actionButtons}
        <button class="ghost-button" type="button" data-route="biblioteca">Volver a biblioteca</button>
      </div>
    </form>
    
    <div class="floating">
      ${mode === 'read' ? `
        <button class="fab green" data-comment="${record.id}" aria-label="Abrir comentarios"><span class="fab-label">Com</span></button>
        ${canEditRecord(record) ? `<button class="fab blue" data-route="editar" data-id="${record.id}" aria-label="Editar resolución"><span class="fab-label">Editar</span></button>` : ''}
      ` : `
        <button class="fab red" data-save-form aria-label="Guardar"><span class="fab-label">Guardar</span></button>
      `}
    </div>
  </main>`;
}

function renderLeer(route) {
  const currentRole = state.currentRole || 'director';
  const record = route.params.id ? findRecord(route.params.id) : fallbackRecord();
  if (!record) return renderNotFound('Resolución', 'biblioteca');
  
  // Privilege check
  if (currentRole === 'practicante_pregrado' && record.sensitivity !== 'Baja') {
    return mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large error-state"><strong class="red-text">Acceso Denegado (Mínimo Privilegio)</strong><span>Su rol (Practicante Pregrado) no tiene permisos para visualizar resoluciones de sensibilidad Media o Alta.</span><br><br><button class="primary-button" data-route="biblioteca">Volver a biblioteca</button></div></section></main>`);
  }
  
  return mount(detailPage(record, 'read'));
}

function renderRegistrar() {
  const currentRole = state.currentRole || 'director';
  if (currentRole === 'practicante_pregrado') {
    return mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large error-state"><strong class="red-text">Acceso Denegado</strong><span>Su rol no tiene autorización para registrar resoluciones.</span><br><br><button class="primary-button" data-route="biblioteca">Volver a biblioteca</button></div></section></main>`);
  }
  mount(detailPage(emptyRecord(), 'new'));
}

function renderEditar(route) {
  const currentRole = state.currentRole || 'director';
  const record = route.params.id ? findRecord(route.params.id) : fallbackRecord();
  if (!record) return renderNotFound('Resolución', 'biblioteca');
  
  // Privilege check
  if (currentRole === 'practicante_pregrado') {
    return mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large error-state"><strong class="red-text">Acceso Denegado</strong><span>Su rol no tiene autorización para editar resoluciones.</span><br><br><button class="primary-button" data-route="biblioteca">Volver a biblioteca</button></div></section></main>`);
  }
  if (currentRole === 'practicante_acade' && record.sensitivity === 'Alta') {
    return mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large error-state"><strong class="red-text">Acceso Denegado</strong><span>Practicante ACADE no tiene autorización para editar resoluciones de sensibilidad Alta.</span><br><br><button class="primary-button" data-route="leer" data-id="${record.id}">Ver ficha</button></div></section></main>`);
  }
  
  // Block editing if certified
  if (record.status === 'Certificada') {
    return mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large error-state"><strong class="red-text">Ficha Inmovilizada</strong><span>Esta ficha se encuentra Certificada por Dirección y no admite modificaciones ordinarias.</span><br><br><button class="primary-button" data-route="leer" data-id="${record.id}">Ver Ficha</button></div></section></main>`);
  }
  
  return mount(detailPage(record, 'edit'));
}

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
  const isNew = mode === 'new';
  const oldStatus = existing.status || 'Borrador';
  
  if (!isNew && !canEditRecord(existing)) {
    showToast('Su rol no tiene autorización para editar esta ficha.');
    return;
  }
  
  if (existing.status === 'Certificada') {
    showToast('Esta ficha está certificada e inmovilizada.');
    return;
  }
  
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
    voto: data.get('adoptionType') === 'Votación' ? (data.get('voto') || '') : '',
    misgin: data.get('misgin')?.trim() || '',
    didehu: data.get('didehu')?.trim() || '',
    observations: data.get('observations')?.trim() || '',
    status: isNew ? 'Borrador' : existing.status,
    categories: (data.get('categories') || '').split(',').map((category) => category.trim()).filter(Boolean),
  });
  
  if (isNew) {
    state.records.unshift(updated);
    addAuditLog(updated.id, 'Creación de ficha', '— -> Borrador');
  } else {
    state.records = state.records.map((record) => (record.id === updated.id ? updated : record));
    addAuditLog(updated.id, 'Edición de datos', `${oldStatus} -> ${updated.status}`);
  }
  
  saveState();
  go('leer', { id: updated.id });
  showToast(isNew ? 'Resolución registrada' : 'Cambios guardados');
}

function summarizeRecords(records, field) {
  return records.reduce((counts, record) => {
    const value = record[field] || 'Sin dato';
    counts[value] = (counts[value] || 0) + 1;
    return counts;
  }, {});
}

function renderAggregatePills(label, counts) {
  const entries = Object.entries(counts);
  if (!entries.length) return '';
  return `<div class="session-aggregates"><span class="aggregate-label">${label}</span>${entries.map(([name, count]) => `<span class="aggregate-pill">${escapeHtml(name)}: ${count}</span>`).join('')}</div>`;
}

function renderSessionCard(session) {
  const records = session.recordIds.map(findRecord).filter(Boolean);
  const itemCounts = renderAggregatePills('Resumen local por ítem', summarizeRecords(records, 'item'));
  const positionCounts = renderAggregatePills('Resumen local por posición', summarizeRecords(records, 'position'));
  return `<article class="session-accordion ${session.featured}"><button class="session-card" type="button" data-session-toggle="${session.id}"><div><h2 class="session-name">${escapeHtml(session.name)}</h2><span class="meta"><span>${escapeHtml(session.dateRange)}</span><span>${escapeHtml(session.type)}</span><span>${records.length} resoluciones</span></span><div class="aggregate-inline">${itemCounts}${positionCounts}</div></div><span class="chevron">v</span></button><div class="session-panel hidden" data-session-panel="${session.id}"><p>${records.length ? 'Resoluciones asociadas a esta sesión:' : 'Sin resoluciones asociadas.'}</p>${itemCounts}${positionCounts}<div class="session-records">${records.map((record) => `<button class="ghost-button" data-route="leer" data-id="${record.id}">${escapeHtml(record.item)} · ${escapeHtml(record.title)}</button>`).join('')}</div><a class="detail-link" href="#${routeTo('detalle-sesion', { id: session.id })}">Abrir detalle de sesión</a></div></article>`;
}

function renderSesiones() {
  const sessions = selectSessions();
  mount(`<main class="screen page">${renderAppBar()}<section class="sessions"><div class="sessions-toolbar"><input class="input" data-session-search placeholder="Buscar sesión" value="${escapeHtml(state.sessionFilters.query)}" /><select class="select" data-session-type><option value="all">Tipo de sesión</option><option ${state.sessionFilters.type === 'Ordinaria' ? 'selected' : ''}>Ordinaria</option><option ${state.sessionFilters.type === 'Especial' ? 'selected' : ''}>Especial</option></select></div><p class="count">${sessions.length} sesiones visibles</p><div class="session-list">${sessions.length ? sessions.map(renderSessionCard).join('') : '<div class="empty-state"><strong>Sin sesiones.</strong><span>Limpia los filtros para restaurar el listado.</span></div>'}</div></section></main>`);
}

function renderStats() {
  const currentRole = state.currentRole || 'director';
  if (currentRole !== 'director') {
    mount(`<main class="screen page">${renderAppBar()}<section class="center"><div class="empty-state large error-state"><strong class="red-text">Acceso Denegado</strong><span>Solo el Director DIDEHU tiene autorización para acceder al panel de estadísticas institucionales.</span><br><br><button class="primary-button" data-route="biblioteca">Volver a biblioteca</button></div></section></main>`);
    return;
  }
  const urgentTasks = state.tasks.filter((task) => task.status === 'urgent').length;
  const favorites = state.records.filter((record) => record.favorite).length;
  mount(`<main class="screen page">${renderAppBar()}<section class="sessions stats-view"><h1>Estadísticas locales</h1><p class="muted-note">Resumen conceptual calculado en el navegador a partir de los datos visibles del prototipo.</p><div class="stats-grid"><article class="stat-card"><strong>${state.records.length}</strong><span>Resoluciones</span></article><article class="stat-card"><strong>${state.sessions.length}</strong><span>Sesiones</span></article><article class="stat-card"><strong>${state.tasks.length}</strong><span>Tareas</span></article><article class="stat-card"><strong>${urgentTasks}</strong><span>Tareas urgentes</span></article><article class="stat-card"><strong>${favorites}</strong><span>Favoritos</span></article></div></section></main>`);
}

function getAccumulativeTags(status) {
  const blue = '<span class="acc-tag acc-blue" title="Sin empezar"></span>';
  const red = '<span class="acc-tag acc-red" title="Urgente"></span>';
  const yellow = '<span class="acc-tag acc-yellow" title="En progreso"></span>';
  const green = '<span class="acc-tag acc-green" title="Completado"></span>';
  const check = '<span class="acc-check">✓</span>';
  
  if (status === 'todo') return `<div class="acc-tags">${blue}</div>`;
  if (status === 'urgent') return `<div class="acc-tags">${blue}${red}</div>`;
  if (status === 'progress') return `<div class="acc-tags">${blue}${red}${yellow}</div>`;
  if (status === 'done') return `<div class="acc-tags">${blue}${red}${yellow}${green}${check}</div>`;
  return '';
}

function renderTaskCard(task) {
  const record = findRecord(task.recordId);
  const session = findSession(task.sessionId);
  return `<article class="task-card ${task.id === parseRoute().params.id ? 'active' : ''}" draggable="true"><button class="task-open" data-route="tareas" data-id="${task.id}"><div class="mini-bar" style="background:${taskColumnColor[task.status]}"></div>${getAccumulativeTags(task.status)}<p class="task-title">${escapeHtml(task.title)}</p><span class="task-context">${escapeHtml(record?.item || 'Sin resolución')} · ${escapeHtml(session?.name || 'Sin sesión')}</span><div class="task-footer"><span class="due">${escapeHtml(task.due)}</span><span class="assignee">${escapeHtml(task.assignee)}</span></div></button></article>`;
}

function renderTareas(route) {
  const selectedTask = route.params.id ? findTask(route.params.id) : null;
  if (route.params.id && !selectedTask) return renderNotFound('Tarea', 'tareas');
  
  const currentRole = state.currentRole || 'director';
  const showAddTaskBtn = currentRole === 'director' 
    ? '<button class="primary-button" data-add-task type="button">Añade una tarea</button>' 
    : '';

  mount(`<main class="screen page">${renderAppBar()}<section class="kanban"><div class="kanban-head"><h1>Tareas</h1>${showAddTaskBtn}</div><div class="board-shell"><div class="board">${Object.keys(taskColumnLabel).map((column) => `<div class="column" data-task-column="${column}"><h2>${taskColumnLabel[column]}</h2>${state.tasks.filter((task) => task.status === column).map(renderTaskCard).join('')}</div>`).join('')}</div>${renderTaskDetail(selectedTask)}</div></section></main>`);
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
  document.querySelectorAll('[data-suggestion-record]').forEach((el) => el.addEventListener('click', () => go('leer', { id: el.dataset.suggestionRecord })));
  document.querySelector('[data-filter-position]')?.addEventListener('change', (event) => { state.filters.position = event.target.value; saveState(); render(); });
  document.querySelector('[data-filter-year]')?.addEventListener('change', (event) => { state.filters.year = event.target.value; saveState(); render(); });
  document.querySelector('[data-search]')?.addEventListener('input', (event) => { state.filters.query = event.target.value; saveState(); renderAndFocus('[data-search]'); });
  document.querySelector('[data-clear-filters]')?.addEventListener('click', () => { state.filters = defaultState().filters; saveState(); render(); });
  document.querySelector('[data-reset-prototype]')?.addEventListener('click', resetPrototypeState);
  document.querySelector('[data-session-search]')?.addEventListener('input', (event) => { state.sessionFilters.query = event.target.value; saveState(); renderAndFocus('[data-session-search]'); });
  document.querySelector('[data-session-type]')?.addEventListener('change', (event) => { state.sessionFilters.type = event.target.value; saveState(); render(); });
  
  // Login
  document.querySelector('[data-login]')?.addEventListener('submit', (event) => {
    event.preventDefault();
    state.currentRole = 'director';
    saveState();
    go('biblioteca');
  });

  // Record Form Save
  document.querySelector('[data-record-form]')?.addEventListener('submit', (event) => {
    event.preventDefault();
    updateRecordFromForm(event.currentTarget);
  });
  document.querySelector('[data-save-form]')?.addEventListener('click', () => document.querySelector('[data-record-form]')?.requestSubmit());
  
  // Comments
  document.querySelectorAll('[data-comment]').forEach((el) => el.addEventListener('click', () => openCommentsDrawer(el.dataset.comment)));
  
  // Drawer
  document.querySelector('[data-drawer-open]')?.addEventListener('click', () => document.querySelector('[data-drawer-backdrop]')?.classList.remove('hidden'));
  document.querySelector('[data-drawer-close]')?.addEventListener('click', () => document.querySelector('[data-drawer-backdrop]')?.classList.add('hidden'));
  document.querySelector('[data-drawer-backdrop]')?.addEventListener('click', (event) => { if (event.target.matches('[data-drawer-backdrop]')) event.currentTarget.classList.add('hidden'); });
  
  // Notifications
  document.querySelector('[data-notifications]')?.addEventListener('click', (event) => { event.stopPropagation(); const popover = document.querySelector('[data-notification-popover]'); popover?.classList.toggle('hidden'); if (!popover?.classList.contains('hidden')) window.setTimeout(() => document.addEventListener('click', (outsideEvent) => { if (!outsideEvent.target.closest('[data-notification-popover]')) popover.classList.add('hidden'); }, { once: true }), 0); });
  
  // Session Accordions
  document.querySelectorAll('[data-session-toggle]').forEach((el) => el.addEventListener('click', () => document.querySelector(`[data-session-panel="${el.dataset.sessionToggle}"]`)?.classList.toggle('hidden')));
  
  // Add task (restricted to Director)
  document.querySelector('[data-add-task]')?.addEventListener('click', () => {
    const task = { id: `task-custom-${Date.now().toString(36)}`, title: 'Nueva tarea de carga', status: 'todo', due: '18 jul', assignee: 'MR', recordId: fallbackRecord().id, sessionId: fallbackSession().id };
    state.tasks.unshift(task);
    saveState();
    go('tareas', { id: task.id });
  });

  // Role Switcher in Appbar
  document.querySelector('[data-role-switcher]')?.addEventListener('change', (event) => {
    state.currentRole = event.target.value;
    saveState();
    render();
    showToast(`Rol cambiado a: ${ROLES[state.currentRole].label}`);
  });

  // Real-time logical validation: enable Voto select only if adoptionType is 'Votación'
  const adoptionSelect = document.querySelector('select[name="adoptionType"]');
  const votoSelect = document.querySelector('select[name="voto"]');
  if (adoptionSelect && votoSelect) {
    const handleAdoptionChange = () => {
      if (adoptionSelect.value === 'Votación') {
        votoSelect.disabled = false;
        votoSelect.removeAttribute('disabled');
        votoSelect.removeAttribute('aria-disabled');
      } else {
        votoSelect.value = '—';
        votoSelect.disabled = true;
        votoSelect.setAttribute('disabled', 'true');
        votoSelect.setAttribute('aria-disabled', 'true');
      }
    };
    adoptionSelect.addEventListener('change', handleAdoptionChange);
  }

  // Real-time Title Input Validation: disable save buttons if title is empty
  const titleInput = document.getElementById('form-title-input');
  const saveBtn = document.getElementById('form-save-btn');
  const fabSaveBtn = document.querySelector('[data-save-form]');
  const titleError = document.getElementById('title-error');
  if (titleInput) {
    const validateTitle = () => {
      const val = titleInput.value.trim();
      if (val === '') {
        titleInput.style.border = '2px solid var(--red)';
        if (titleError) titleError.style.display = 'block';
        if (saveBtn) saveBtn.disabled = true;
        if (fabSaveBtn) fabSaveBtn.disabled = true;
      } else {
        titleInput.style.border = '';
        if (titleError) titleError.style.display = 'none';
        if (saveBtn) saveBtn.disabled = false;
        if (fabSaveBtn) fabSaveBtn.disabled = false;
      }
    };
    titleInput.addEventListener('input', validateTitle);
    validateTitle(); // Run immediately to set initial state
  }

  // Workflow Action Event Listeners
  document.querySelectorAll('[data-workflow-action]').forEach((el) => {
    el.addEventListener('click', () => {
      const action = el.dataset.workflowAction;
      const record = findRecord(el.dataset.id);
      if (!record) return;
      
      const oldStatus = record.status || 'Borrador';

      if (action === 'enviar_revision') {
        if (!canEditRecord(record)) {
          showToast('Su rol no tiene autorización para modificar esta ficha.');
          return;
        }
        record.status = 'En revisión';
        addAuditLog(record.id, 'Envío a revisión (Solicitud de validación)', `${oldStatus} -> En revisión`);
        saveState();
        render();
        window.scrollTo(0, 0);
        showToast('Ficha enviada a revisión de la jefatura');
      } else if (action === 'certificar') {
        const confirmed = confirm('¿Confirma la validación electrónica de esta resolución para proceder a su certificación e inmovilización definitiva?');
        if (confirmed) {
          record.status = 'Certificada';
          addAuditLog(record.id, 'Certificación e inmovilización de Ficha', `${oldStatus} -> Certificada`);
          saveState();
          render();
          window.scrollTo(0, 0);
          showToast('Ficha certificada e inmovilizada con éxito');
        }
      } else if (action === 'rechazar') {
        const reason = prompt('Ingrese el motivo del rechazo de la ficha (obligatorio):');
        if (reason === null) return; // cancelled
        if (reason.trim() === '') {
          alert('Debe ingresar un motivo para poder rechazar la ficha.');
          return;
        }
        record.status = 'Rechazada';
        record.comments = record.comments || [];
        record.comments.push(`Rechazado por Dirección: ${reason}`);
        addAuditLog(record.id, 'Rechazo con observaciones por Dirección', `${oldStatus} -> Rechazada`);
        saveState();
        render();
        window.scrollTo(0, 0);
        showToast('Ficha rechazada y devuelta para corrección');
      }
    });
  });

  // Task Drag and Drop
  document.querySelectorAll('.task-card').forEach((card) => {
    card.addEventListener('dragstart', (event) => {
      event.dataTransfer.setData('text/plain', card.querySelector('.task-open').dataset.id);
    });
  });
  
  document.querySelectorAll('[data-task-column]').forEach((column) => {
    column.addEventListener('dragover', (event) => {
      event.preventDefault();
      column.classList.add('drag-over');
    });
    column.addEventListener('dragleave', () => {
      column.classList.remove('drag-over');
    });
    column.addEventListener('drop', (event) => {
      event.preventDefault();
      column.classList.remove('drag-over');
      const taskId = event.dataTransfer.getData('text/plain');
      const task = findTask(taskId);
      if (task) {
        const oldStatus = task.status;
        const newStatus = column.dataset.taskColumn;
        if (oldStatus !== newStatus) {
          task.status = newStatus;
          saveState();
          render();
          showToast(`Tarea movida a: ${taskColumnLabel[newStatus]}`);
        }
      }
    });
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
