const list = document.querySelector('#incident-list');
const detail = document.querySelector('#detail');
let incidents = [];

function badgeClass(value) {
  return value === 'SEV-1' ? '' : value === 'Resolved' ? 'resolved' : 'sev2';
}

function renderList() {
  list.innerHTML = incidents.map((incident, index) => `
    <article class="incident ${index === 0 ? 'selected' : ''}" data-id="${incident.id}">
      <div class="row"><h3>${incident.title}</h3><span class="badge ${badgeClass(incident.status === 'Resolved' ? 'Resolved' : incident.severity)}">${incident.status === 'Resolved' ? 'RESOLVED' : incident.severity}</span></div>
      <div class="row"><span class="meta">${incident.id} · ${incident.service}</span><span class="meta">${new Date(incident.started_at).toLocaleString()}</span></div>
    </article>`).join('');
  list.querySelectorAll('.incident').forEach(el => el.addEventListener('click', () => selectIncident(el.dataset.id)));
  document.querySelector('#open-count').textContent = incidents.filter(i => i.status !== 'Resolved').length;
  document.querySelector('#sev-count').textContent = incidents.filter(i => i.status !== 'Resolved' && i.severity === 'SEV-1').length;
  document.querySelector('#feed-count').textContent = `${incidents.length} EVENTS`;
}

function selectIncident(id) {
  const incident = incidents.find(item => item.id === id);
  list.querySelectorAll('.incident').forEach(el => el.classList.toggle('selected', el.dataset.id === id));
  document.querySelector('#detail-title').textContent = incident.title;
  const severity = document.querySelector('#severity');
  severity.textContent = incident.status === 'Resolved' ? 'RESOLVED' : incident.severity;
  severity.className = `badge ${badgeClass(incident.status === 'Resolved' ? 'Resolved' : incident.severity)}`;
  detail.innerHTML = `
    <section class="detail-section"><div class="tag">Incident context</div><div class="evidence"><span>● ${incident.id} · ${incident.service}</span>Started ${new Date(incident.started_at).toLocaleString()}<div class="source">Deployment: ${incident.deployment}</div></div>
    <div class="tag" style="margin-top:15px">Symptoms</div>${incident.symptoms.map(s => `<div class="evidence">${s}</div>`).join('')}</section>
    <section class="detail-section"><div class="tag">Historical evidence</div>${incident.evidence.map(e => `<div class="evidence"><span>● ${e.kind}</span>${e.text}<div class="source">Source: ${e.source}</div></div>`).join('')}</section>
    ${incident.hypotheses.length ? `<section class="detail-section"><div class="tag">Candidate explanations · not confirmed</div>${incident.hypotheses.map(h => `<div class="hypothesis"><span>◇ ${h.name} · ${h.confidence}</span>${h.basis}</div>`).join('')}</section>` : ''}`;
}

fetch('/api/incidents').then(r => { if (!r.ok) throw new Error('API unavailable'); return r.json(); }).then(data => {
  incidents = data;
  renderList();
  if (incidents.length) selectIncident(incidents[0].id);
}).catch(() => { list.innerHTML = '<p class="muted pad">Could not load incidents. Start the local server and refresh.</p>'; });
