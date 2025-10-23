const API_BASE = "http://127.0.0.1:8000";

const App = (() => {
  let map, markersLayer, linesLayer, desiredMarker;
  let desired = { nome: "", latitude: 0, longitude: 0 };
  let itens = [];

  const qs = (sel) => document.querySelector(sel);

  async function init() {
    await loadDesired();
    setupMap();
    bindUI();
    await applyFilters();
  }

  function bindUI() {
    qs('#btnAplicar').addEventListener('click', applyFilters);
    qs('#btnSalvarDesejado').addEventListener('click', saveDesired);
    qs('#btnRecalcular').addEventListener('click', recalcDistances);
    qs('#btnExport').setAttribute('href', `${API_BASE}/export/csv`);
  }

  async function loadDesired() {
    const res = await fetch(`${API_BASE}/config/local_desejado`);
    const data = await res.json();
    desired = data;
    qs('#nomeDesejado').value = data.nome;
    qs('#latDesejado').value = data.latitude;
    qs('#lngDesejado').value = data.longitude;
  }

  function setupMap() {
    map = L.map('map').setView([desired.latitude, desired.longitude], 13);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap'
    }).addTo(map);

    markersLayer = L.layerGroup().addTo(map);
    linesLayer = L.layerGroup().addTo(map);

    if (desiredMarker) desiredMarker.remove();
    desiredMarker = L.marker([desired.latitude, desired.longitude], {
      title: desired.nome
    }).addTo(map).bindPopup(`<b>${desired.nome}</b>`);
  }

  function readFilters() {
    return {
      search: qs('#search').value || undefined,
      min_area: numOrUndefined(qs('#minArea').value),
      max_area: numOrUndefined(qs('#maxArea').value),
      min_valor_pacote: numOrUndefined(qs('#minPacote').value),
      max_valor_pacote: numOrUndefined(qs('#maxPacote').value),
      max_distancia: numOrUndefined(qs('#maxDist').value),
      sort_by: qs('#sortBy').value || undefined,
      sort_order: qs('#sortOrder').value || 'asc'
    };
  }

  function numOrUndefined(v) { const n = parseFloat(v); return isNaN(n) ? undefined : n; }

  async function applyFilters() {
    const f = readFilters();
    const params = new URLSearchParams();
    Object.entries(f).forEach(([k, v]) => {
      if (v !== undefined && v !== '') params.append(k, v);
    });
    const url = `${API_BASE}/imoveis` + (params.toString() ? `?${params.toString()}` : '');
    const res = await fetch(url);
    itens = await res.json();
    renderList();
    renderMap();
  }

  function renderList() {
    const ul = qs('#lista');
    ul.innerHTML = '';
    itens.forEach(it => {
      const li = document.createElement('li');
      li.innerHTML = `
        <label>
          <input type="checkbox" data-id="${it.id}" checked />
          <span class="title">#${it.id} · ${it.local}</span>
        </label>
        <div class="meta">
          <a href="${it.link_acesso}" target="_blank">link</a>
          <span>área: ${it.area ?? '-'} m²</span>
          <span>pacote: R$ ${fmt(it.valor_pacote)}</span>
          <span>dist: ${fmt(it.distancia_local_desejado)} km</span>
        </div>`;
      ul.appendChild(li);
      li.querySelector('input').addEventListener('change', renderMap);
      li.addEventListener('mouseenter', () => highlight(it.id, true));
      li.addEventListener('mouseleave', () => highlight(it.id, false));
    });
  }

  function fmt(v) { return v == null ? '-' : Number(v).toFixed(2); }

  function renderMap() {
    markersLayer.clearLayers();
    linesLayer.clearLayers();

    const selectedIds = Array.from(document.querySelectorAll('#lista input[type="checkbox"]:checked')).map(x => +x.dataset.id);
    const selected = itens.filter(it => selectedIds.includes(it.id));

    selected.forEach(it => {
      const m = L.marker([it.latitude, it.longitude], { title: it.local }).addTo(markersLayer);
      m.bindPopup(`
        <b>${it.local}</b><br/>
        pacote: R$ ${fmt(it.valor_pacote)}<br/>
        distância: ${fmt(it.distancia_local_desejado)} km<br/>
        <a href="${it.link_acesso}" target="_blank">abrir link</a>
      `);
      const line = L.polyline([[desired.latitude, desired.longitude], [it.latitude, it.longitude]], { color: '#2c7be5', weight: 2, opacity: 0.7 }).addTo(linesLayer);
      m._line = line;
      m._id = it.id;
    });

    if (selected.length > 0) {
      const bounds = L.latLngBounds(selected.map(it => [it.latitude, it.longitude]).concat([[desired.latitude, desired.longitude]]));
      map.fitBounds(bounds, { padding: [20, 20] });
    }
  }

  function highlight(id, on) {
    // simple placeholder for hover highlight by re-rendering lines
    // Could store references to markers/lines by id for richer effects
  }

  async function saveDesired() {
    const payload = {
      nome: qs('#nomeDesejado').value,
      latitude: parseFloat(qs('#latDesejado').value),
      longitude: parseFloat(qs('#lngDesejado').value),
      recalcular_distancias: false,
    };
    await fetch(`${API_BASE}/config/local_desejado`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    await loadDesired();
    setupMap();
    renderMap();
  }

  async function recalcDistances() {
    await fetch(`${API_BASE}/imoveis/recalcular_distancias`, { method: 'POST' });
    await applyFilters();
  }

  return { init };
})();

