const API = 'http://localhost:5000';

const SYMPTOMS = [
    'Fever', 'Cough', 'Fatigue', 'Headache', 'Nausea', 'Vomiting',
    'Chest Pain', 'Shortness Of Breath', 'Sore Throat', 'Runny Nose',
    'Muscle Pain', 'Joint Pain', 'Skin Rash', 'Diarrhea', 'Abdominal Pain',
    'Loss Of Appetite', 'Sweating', 'Chills', 'Dizziness', 'Back Pain'
];

const RAW_SYMPTOMS = SYMPTOMS.map(s => s.toLowerCase().replace(/ /g, '_'));

let selected = new Set();

function init() {
    renderChips(SYMPTOMS);
}

function renderChips(list) {
    const container = document.getElementById('chipsContainer');
    container.innerHTML = '';
    list.forEach(sym => {
        const chip = document.createElement('div');
        chip.className = 'chip' + (selected.has(sym) ? ' selected' : '');
        chip.textContent = sym;
        chip.dataset.sym = sym;
        chip.onclick = () => toggleChip(sym, chip);
        container.appendChild(chip);
    });
}

function filterChips(query) {
    const filtered = SYMPTOMS.filter(s => s.toLowerCase().includes(query.toLowerCase()));
    renderChips(filtered);
}

function toggleChip(sym, el) {
    if (selected.has(sym)) {
        selected.delete(sym);
        el.classList.remove('selected');
    } else {
        selected.add(sym);
        el.classList.add('selected');
    }
    updateSelected();
}

function updateSelected() {
    const container = document.getElementById('selectedSymptoms');
    const hint = document.getElementById('noSymptomsHint');
    const count = document.getElementById('selectedCount');
    const predictBtn = document.getElementById('predictBtn');

    count.textContent = `(${selected.size} selected)`;
    predictBtn.disabled = selected.size === 0;

    if (selected.size === 0) {
        container.innerHTML = '';
        hint && container.appendChild(document.createElement('span'));
        container.innerHTML = '<span class="text-muted text-sm">No symptoms selected yet. Click chips above to add.</span>';
        return;
    }

    container.innerHTML = '';
    selected.forEach(sym => {
        const chip = document.createElement('div');
        chip.className = 'selected-chip';
        chip.innerHTML = `${sym} <span class="remove" onclick="removeSymptom('${sym}')">×</span>`;
        container.appendChild(chip);
    });
}

function removeSymptom(sym) {
    selected.delete(sym);
    // Update chip visuals
    document.querySelectorAll('.chip').forEach(el => {
        if (el.dataset.sym === sym) el.classList.remove('selected');
    });
    updateSelected();
}

function clearAll() {
    selected.clear();
    document.querySelectorAll('.chip').forEach(el => el.classList.remove('selected'));
    updateSelected();
    document.getElementById('resultSection').classList.add('hidden');
    document.getElementById('errorBox').classList.add('hidden');
    document.getElementById('symptomSearch').value = '';
    renderChips(SYMPTOMS);
}

async function predictDisease() {
    if (selected.size === 0) return;

    const btn = document.getElementById('predictBtn');
    const btnText = document.getElementById('btnText');
    const btnIcon = document.getElementById('btnIcon');
    const spinner = document.getElementById('spinner');
    const errorBox = document.getElementById('errorBox');
    const resultSection = document.getElementById('resultSection');

    btn.disabled = true;
    btnText.textContent = 'Analyzing...';
    btnIcon.classList.add('hidden');
    spinner.classList.remove('hidden');
    errorBox.classList.add('hidden');
    resultSection.classList.add('hidden');

    try {
        const payload = { symptoms: Array.from(selected).map(s => s.toLowerCase().replace(/ /g, '_')) };
        const res = await fetch(`${API}/api/symptom-predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (!res.ok || data.error) {
            showError(data.error || 'Prediction failed. Please try again.');
            return;
        }

        renderResults(data);
    } catch (e) {
        showError('Cannot connect to the backend server. Make sure Flask is running on http://localhost:5000');
    } finally {
        btn.disabled = false;
        btnText.textContent = 'Predict Disease';
        btnIcon.classList.remove('hidden');
        spinner.classList.add('hidden');
        btn.disabled = selected.size === 0;
    }
}

function showError(msg) {
    const box = document.getElementById('errorBox');
    box.className = 'alert alert-error mt-2';
    box.innerHTML = `<span>⚠️</span><span>${msg}</span>`;
}

const SEVERITY_CONFIG = {
    low: { label: 'Low Severity', cls: 'badge-low', fill: 'fill-green', icon: '🟢' },
    moderate: { label: 'Moderate Severity', cls: 'badge-moderate', fill: 'fill-yellow', icon: '🟡' },
    high: { label: 'High Severity', cls: 'badge-high', fill: 'fill-red', icon: '🔴' },
};

function renderResults(data) {
    const section = document.getElementById('resultSection');
    const preds = data.predictions;

    const html = `
    <div class="section-heading" style="margin-bottom:1rem;">
      <span style="font-size:1.4rem">📊</span>
      <h2 style="font-size:1.2rem;">Prediction Results</h2>
    </div>
    <div class="result-grid">
      ${preds.map((p, i) => {
        const sev = SEVERITY_CONFIG[p.severity] || SEVERITY_CONFIG.moderate;
        const barWidth = Math.max(p.probability, 3);
        return `
          <div class="result-card" style="border-top: 2px solid ${i === 0 ? 'var(--accent)' : 'var(--border)'};">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;flex-wrap:wrap;margin-bottom:0.75rem;">
              <div>
                ${i === 0 ? '<div class="badge" style="background:rgba(79,142,247,0.15);color:var(--accent);border:1px solid var(--accent);margin-bottom:4px;font-size:0.7rem;">TOP PREDICTION</div>' : ''}
                <div style="font-size:1.05rem;font-weight:700;">${p.disease}</div>
              </div>
              <span class="badge ${sev.cls}">${sev.icon} ${sev.label}</span>
            </div>
            <div style="margin-bottom:0.75rem;">
              <div style="display:flex;justify-content:space-between;font-size:0.82rem;margin-bottom:4px;">
                <span class="text-muted">Confidence</span>
                <span class="font-bold">${p.probability}%</span>
              </div>
              <div class="progress-bar-wrap">
                <div class="progress-bar-fill ${sev.fill}" style="width:${barWidth}%"></div>
              </div>
            </div>
            <div class="divider"></div>
            <div style="font-size:0.82rem;font-weight:600;color:var(--text-secondary);margin-bottom:0.4rem;">Precautions</div>
            <ul class="precaution-list">
              ${p.precautions.map(pre => `<li>${pre}</li>`).join('')}
            </ul>
            ${p.consult_doctor ? `<div style="margin-top:0.75rem;padding:8px 12px;background:rgba(239,68,68,0.1);border-radius:6px;font-size:0.82rem;color:var(--red);font-weight:600;">⚕️ Consult a doctor if symptoms persist or worsen</div>` : ''}
          </div>`;
    }).join('')}
    </div>
    <div class="alert alert-info mt-2" style="font-size:0.8rem;">
      ℹ️ These predictions are based on symptom patterns and are for informational purposes only. Always consult a healthcare professional for diagnosis.
    </div>
  `;

    section.innerHTML = html;
    section.classList.remove('hidden');
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

init();
