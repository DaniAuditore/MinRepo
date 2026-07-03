const app = document.querySelector('#app');

const routes = {
  login: renderLogin,
  biblioteca: renderBiblioteca,
  leer: renderLeer,
  registrar: renderRegistrar,
  editar: renderEditar,
  sesiones: renderSesiones,
  'detalle-sesion': renderDetalleSesion,
  tareas: renderTareas,
};

const records = [
  {
    status: 'status-red',
    title: 'Fomento de la Cooperación Técnica y el Desarrollo de Capacidades en la Esfera de los Derechos Humanos',
    item: 'ÍTEM L',
    group: 'Lorem Group',
    year: '2025',
    sensitivity: 'Alta',
  },
  {
    status: 'status-green',
    title: 'Promoción y protección de los derechos humanos en procesos internacionales',
    item: 'ÍTEM 3',
    group: 'Core Group',
    year: '2024',
    sensitivity: 'Media',
  },
  {
    status: 'status-yellow',
    title: 'Informe sobre mecanismos de cooperación y seguimiento regional',
    item: 'ÍTEM 7',
    group: 'Chile',
    year: '2023',
    sensitivity: 'Baja',
  },
];

function go(route) {
  window.location.hash = route;
}

function currentRoute() {
  return window.location.hash.replace('#', '') || 'login';
}

function mount(html) {
  app.innerHTML = html;
  bindCommonActions();
}

function appBar() {
  return `
    <header class="topbar">
      <div class="brand">
        <button class="menu-button" data-route="biblioteca" aria-label="Abrir biblioteca">☰</button>
        <div class="logo-mark">GOB</div>
        <div class="brand-text">Ministerio de Relaciones Exteriores<br />Subsecretaría de Relaciones Exteriores</div>
      </div>
      <nav class="top-actions" aria-label="Navegación principal">
        <button class="icon-button" data-route="biblioteca" title="Biblioteca">⌕</button>
        <button class="icon-button" data-route="sesiones" title="Sesiones">▦</button>
        <button class="icon-button" data-route="tareas" title="Tareas">☑</button>
        <button class="icon-button" data-route="registrar" title="Registrar">＋</button>
        <div class="avatar" aria-label="Perfil">CR</div>
      </nav>
    </header>`;
}

function renderLogin() {
  mount(`
    <main class="screen login-screen">
      <header class="topbar">
        <div class="brand">
          <div class="logo-mark">GOB</div>
          <div class="brand-text">Ministerio de Relaciones Exteriores<br />Subsecretaría de Relaciones Exteriores</div>
        </div>
      </header>
      <section class="login-main">
        <form class="login-card" data-login>
          <div class="logo-mark">GOB</div>
          <h1 class="login-title">REPOSITORIO DIGITAL</h1>
          <label class="field">Usuario<input class="input" name="user" autocomplete="username" placeholder="Usuario" /></label>
          <label class="field">Contraseña<input class="input" name="password" type="password" autocomplete="current-password" placeholder="Contraseña" /></label>
          <button class="primary-button" type="submit">Ingresar</button>
        </form>
      </section>
    </main>`);
}

function filters() {
  return `
    <aside class="filters">
      <h2>Categorías</h2>
      <div class="chips" aria-label="Filtros de categoría">
        ${['Cambio Climático', 'NNA', 'LGBTQ+', 'Pueblos Indígenas', 'PCD', 'Tortura', '+'].map((chip, i) => `<button class="chip ${i === 0 ? 'active' : ''}" data-chip>${chip}</button>`).join('')}
      </div>
      <p class="filter-label">Posición de Chile</p>
      <select class="select"><option>Todas las posiciones</option><option>Copatrocina</option><option>Observa</option><option>Negocia</option></select>
      <p class="filter-label">Año</p>
      <select class="select"><option>2025</option><option>2024</option><option>2023</option></select>
    </aside>`;
}

function resultCards(target = 'leer') {
  return records.map((record) => `
    <button class="result-card" data-route="${target}">
      <span class="${record.status}" aria-hidden="true"></span>
      <span class="result-body">
        <h3 class="result-title">${record.title}</h3>
        <span class="meta"><span>${record.item}</span><span>${record.group}</span><span>${record.year}</span><span>Sensibilidad ${record.sensitivity}</span></span>
      </span>
      <span class="star" aria-label="Favorito">☆</span>
    </button>`).join('');
}

function renderBiblioteca() {
  mount(`
    <main class="screen page">
      ${appBar()}
      <section class="layout">
        ${filters()}
        <div class="main-content">
          <div class="search-row"><input class="input" data-search placeholder="Buscar resolución, sesión o categoría" /><button class="primary-button" data-route="registrar">Registrar</button></div>
          <p class="count">2.000.304 de resultados</p>
          <div class="sort-row"><button class="sort-box">Nombre <span>↕</span></button><button class="sort-box">Sensibilidad <span>↕</span></button><button class="sort-box">Año <span>↕</span></button><button class="sort-box">Ítem <span>↕</span></button></div>
          <div class="result-list" data-results>${resultCards('leer')}</div>
        </div>
      </section>
    </main>`);
}

function detailRows(editable = false) {
  const control = (value, type = 'input') => editable
    ? type === 'textarea' ? `<textarea class="textarea">${value}</textarea>` : `<input class="input" value="${value}" />`
    : value;
  return `
    <div class="detail-grid"><div class="detail-label">Composición Core Group</div><div class="detail-value">${control('Chile, México, Costa Rica y Uruguay')}</div></div>
    <div class="detail-grid"><div class="detail-label">Periodicidad</div><div class="detail-value">${editable ? '<select class="select"><option>Anual</option><option>Bianual</option></select>' : 'Anual'}</div></div>
    <div class="detail-grid"><div class="detail-label">Resumen Ejecutivo</div><div class="detail-value">${control('Documento de seguimiento para cooperación técnica, capacidades institucionales y agenda de derechos humanos.', 'textarea')}</div></div>`;
}

function detailPage({ mode = 'read' } = {}) {
  const editable = mode !== 'read';
  const title = mode === 'new' ? 'Escribe el nombre de la resolución aquí...' : records[0].title;
  return `
    <main class="screen page">
      ${appBar()}
      <section class="center">
        <article class="detail-card">
          <div class="detail-head">
            <div class="detail-title">${editable ? `<textarea class="textarea">${title}</textarea>` : title}</div>
            <div class="detail-cell">ÍTEM L ${editable ? '<span>⌄</span>' : ''}</div>
            <div class="detail-cell">Lorem Group ${editable ? '<span>⌄</span>' : ''}</div>
          </div>
          ${detailRows(editable)}
        </article>
        <div class="year-band">Año <select class="select" style="max-width:160px"><option>2025</option><option>2024</option></select></div>
        <article class="year-card">
          <div class="detail-grid"><div class="detail-label">Sesión</div><div class="detail-value">58° Consejo de Derechos Humanos</div></div>
          <div class="detail-grid"><div class="detail-label">Nomenclatura</div><div class="detail-value">A/HRC/58/L.12</div></div>
          <div class="detail-grid"><div class="detail-label">Estado</div><div class="detail-value">${editable ? '<input class="input" value="En revisión" />' : 'En revisión'}</div></div>
        </article>
      </section>
      <div class="floating">
        ${mode === 'read' ? '<button class="fab green" data-toast="Comentario agregado">☰</button><button class="fab blue" data-route="editar">✎</button>' : '<button class="fab red" data-route="leer" data-toast="Cambios guardados">✓</button>'}
      </div>
    </main>`;
}

function renderLeer() { mount(detailPage()); }
function renderRegistrar() { mount(detailPage({ mode: 'new' })); }
function renderEditar() { mount(detailPage({ mode: 'edit' })); }

function renderSesiones() {
  mount(`
    <main class="screen page">
      ${appBar()}
      <section class="sessions">
        <div class="sessions-toolbar"><input class="input" placeholder="Buscar sesión" /><select class="select"><option>Tipo de sesión</option><option>Ordinaria</option><option>Especial</option></select></div>
        <div class="session-list">
          ${sessionCard('58° Consejo de Derechos Humanos', '24 febrero - 04 abril 2025', 'featured-yellow')}
          ${sessionCard('Sesión especial sobre cooperación técnica', '16 mayo 2025', 'featured-purple')}
          ${sessionCard('57° Consejo de Derechos Humanos', '09 septiembre - 11 octubre 2024')}
          ${sessionCard('Examen Periódico Universal', '20 enero - 31 enero 2024')}
        </div>
      </section>
    </main>`);
}

function sessionCard(name, date, extra = '') {
  return `<a class="session-card ${extra}" href="#detalle-sesion"><span><h2 class="session-name">${name}</h2><span class="meta">${date}</span></span><span class="chevron">›</span></a>`;
}

function renderDetalleSesion() {
  mount(`
    <main class="screen page">
      ${appBar()}
      <section class="layout">
        ${filters()}
        <div class="main-content">
          <div class="search-row"><input class="input" placeholder="Buscar dentro de la sesión" /><button class="primary-button" data-route="sesiones">Sesiones</button></div>
          <p class="count">58° Consejo de Derechos Humanos</p>
          <div class="sort-row"><button class="sort-box">Nombre <span>↕</span></button><button class="sort-box">Sensibilidad <span>↕</span></button><button class="sort-box">Año <span>↕</span></button><button class="sort-box">Ítem <span>↕</span></button></div>
          <div class="result-list">${resultCards('leer')}</div>
        </div>
      </section>
    </main>`);
}

function renderTareas() {
  const columns = [
    ['Sin empezar', 'Preparar minuta de posición', 'Revisar historial de votación'],
    ['Urgente', 'Validar texto del Core Group', 'Enviar observaciones'],
    ['En progreso', 'Completar ficha 2025', 'Coordinar comentarios'],
    ['Completado', 'Cargar nomenclatura', 'Actualizar categorías'],
  ];
  mount(`
    <main class="screen page">
      ${appBar()}
      <section class="kanban">
        <h1>Tareas</h1>
        <div class="board">${columns.map((column, index) => `<div class="column"><h2>${column[0]}</h2>${column.slice(1).map((task, i) => taskCard(task, index, i)).join('')}</div>`).join('')}</div>
      </section>
    </main>`);
}

function taskCard(title, columnIndex, taskIndex) {
  const colors = ['var(--red)', 'var(--yellow)', 'var(--blue)', 'var(--green)'];
  return `<button class="task-card" data-toast="Tarea seleccionada"><div class="mini-bar" style="background:${colors[columnIndex]}"></div><p class="task-title">${title}</p><div class="task-footer"><span class="due">${taskIndex ? '28 mar' : '14 mar'}</span><span class="assignee">CR</span></div></button>`;
}

function bindCommonActions() {
  document.querySelectorAll('[data-route]').forEach((el) => el.addEventListener('click', () => go(el.dataset.route)));
  document.querySelectorAll('[data-chip]').forEach((el) => el.addEventListener('click', () => el.classList.toggle('active')));
  document.querySelectorAll('[data-toast]').forEach((el) => el.addEventListener('click', () => showToast(el.dataset.toast)));
  const login = document.querySelector('[data-login]');
  if (login) login.addEventListener('submit', (event) => { event.preventDefault(); go('biblioteca'); });
  const search = document.querySelector('[data-search]');
  if (search) search.addEventListener('input', () => filterResults(search.value));
}

function filterResults(value) {
  const list = document.querySelector('[data-results]');
  const visible = records.filter((record) => record.title.toLowerCase().includes(value.toLowerCase()) || record.item.toLowerCase().includes(value.toLowerCase()));
  list.innerHTML = visible.length ? visible.map((record) => `
    <button class="result-card" data-route="leer">
      <span class="${record.status}" aria-hidden="true"></span>
      <span class="result-body"><h3 class="result-title">${record.title}</h3><span class="meta"><span>${record.item}</span><span>${record.group}</span><span>${record.year}</span><span>Sensibilidad ${record.sensitivity}</span></span></span>
      <span class="star">☆</span>
    </button>`).join('') : '<p class="count">Sin resultados para la búsqueda.</p>';
  list.querySelectorAll('[data-route]').forEach((el) => el.addEventListener('click', () => go(el.dataset.route)));
}

function showToast(message) {
  document.querySelector('.toast')?.remove();
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = message;
  document.body.appendChild(toast);
  window.setTimeout(() => toast.remove(), 1800);
}

function render() {
  const route = currentRoute();
  (routes[route] || routes.login)();
}

window.addEventListener('hashchange', render);
render();
