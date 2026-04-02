const API = 'http://localhost:5000';

function fillSample() {
    document.getElementById('age').value = 45;
    document.getElementById('gender').value = 'male';
    document.getElementById('bmi').value = 27.5;
    document.getElementById('bp').value = 130;
    document.getElementById('glucose').value = 115;
}

function resetForm() {
    ['age', 'bmi', 'bp', 'glucose'].forEach(id => document.getElementById(id).value = '');
    document.getElementById('gender').value = '';
    document.getElementById('resultSection').classList.add('hidden');
    document.getElementById('errorBox').classList.add('hidden');
}

async function calculateRisk() {
    const age = document.getElementById('age').value;
    const gender = document.getElementById('gender').value;
    const bmi = document.getElementById('bmi').value;
    const bp = document.getElementById('bp').value;
    const glucose = document.getElementById('glucose').value;

    if (!age || !gender || !bmi || !bp || !glucose) {
        showError('Please fill in all fields before calculating.');
        return;
    }

    setLoading(true);
    document.getElementById('errorBox').classList.add('hidden');
    document.getElementById('resultSection').classList.add('hidden');

    try {
        const res = await fetch(`${API}/api/risk-calculate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ age: +age, gender, bmi: +bmi, blood_pressure: +bp, glucose: +glucose })
        });

        const data = await res.json();
        if (!res.ok || data.error) { showError(data.error || 'Calculation failed.'); return; }
        renderResults(data);
    } catch (e) {
        showError('Cannot connect to the backend server. Make sure Flask is running on http://localhost:5000');
    } finally {
        setLoading(false);
    }
}

function setLoading(on) {
    const btn = document.getElementById('calcBtn');
    const icon = document.getElementById('calcIcon');
    const text = document.getElementById('calcText');
    const spinner = document.getElementById('spinner');
    btn.disabled = on;
    icon.classList.toggle('hidden', on);
    spinner.classList.toggle('hidden', !on);
    text.textContent = on ? 'Calculating...' : 'Calculate Risk';
}

function showError(msg) {
    const box = document.getElementById('errorBox');
    box.className = 'alert alert-error mt-2';
    box.innerHTML = `<span>⚠️</span><span>${msg}</span>`;
}

const CAT_CONFIG = {
    low: { color: 'var(--green)', label: 'Low Risk', icon: '🟢', fill: 'fill-green' },
    moderate: { color: 'var(--yellow)', label: 'Moderate Risk', icon: '🟡', fill: 'fill-yellow' },
    high: { color: 'var(--red)', label: 'High Risk', icon: '🔴', fill: 'fill-red' },
};

function riskGauge(title, emoji, risk, category) {
    const cfg = CAT_CONFIG[category] || CAT_CONFIG.moderate;
    const badgeCls = category === 'low' ? 'badge-low' : category === 'moderate' ? 'badge-moderate' : 'badge-high';
    const clampedW = Math.max(risk, 3);
    return `
    <div class="result-card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem;">
        <div style="font-size:1rem;font-weight:700;">${emoji} ${title}</div>
        <span class="badge ${badgeCls}">${cfg.icon} ${cfg.label}</span>
      </div>
      <div class="gauge-wrap" style="padding:0.5rem 0 1rem;">
        <div class="gauge-label">Risk Score</div>
        <div class="gauge-value" style="color:${cfg.color};">${risk}%</div>
        <div class="progress-bar-wrap" style="height:12px;margin-top:0.5rem;">
          <div class="progress-bar-fill ${cfg.fill}" style="width:${clampedW}%;"></div>
        </div>
        <div style="display:flex;justify-content:space-between;font-size:0.75rem;color:var(--text-muted);margin-top:4px;">
          <span>0% Low</span><span>50%</span><span>100% High</span>
        </div>
      </div>
    </div>`;
}

function renderResults(data) {
    const section = document.getElementById('resultSection');
    const dia = data.diabetes;
    const heart = data.heart_disease;
    const inp = data.inputs;

    section.innerHTML = `
    <div class="section-heading" style="margin-bottom:1rem;">
      <span style="font-size:1.4rem;">📊</span>
      <h2 style="font-size:1.2rem;">Risk Assessment Results</h2>
    </div>
    <div style="margin-bottom:0.75rem;padding:12px 16px;background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius-sm);font-size:0.85rem;color:var(--text-secondary);">
      Assessed for: <strong style="color:var(--text-primary);">${inp.gender}, Age ${inp.age}</strong> ·
      BMI <strong style="color:var(--text-primary);">${inp.bmi}</strong> ·
      BP <strong style="color:var(--text-primary);">${inp.blood_pressure} mmHg</strong> ·
      Glucose <strong style="color:var(--text-primary);">${inp.glucose} mg/dL</strong>
    </div>
    <div class="result-grid">
      ${riskGauge('Diabetes Risk', '🍬', dia.risk_percent, dia.category)}
      ${riskGauge('Heart Disease Risk', '💔', heart.risk_percent, heart.category)}
    </div>
    <div class="result-grid" style="margin-top:1rem;">
      <div class="result-card">
        <div style="font-size:0.95rem;font-weight:700;margin-bottom:0.75rem;">🍬 Diabetes Prevention Tips</div>
        <ul class="tip-list">${dia.tips.map(t => `<li>${t}</li>`).join('')}</ul>
      </div>
      <div class="result-card">
        <div style="font-size:0.95rem;font-weight:700;margin-bottom:0.75rem;">❤️ Heart Disease Prevention Tips</div>
        <ul class="tip-list">${heart.tips.map(t => `<li>${t}</li>`).join('')}</ul>
      </div>
    </div>
    <div class="alert alert-info mt-2" style="font-size:0.8rem;">
      ℹ️ These risk scores are estimates based on statistical models. They are not a diagnosis. Please consult a qualified medical professional.
    </div>`;

    section.classList.remove('hidden');
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}
