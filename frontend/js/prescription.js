const API = 'http://localhost:5000';

function addMedicineField() {
    const list = document.getElementById('medicineList');
    const item = document.createElement('div');
    item.className = 'medicine-item';
    item.innerHTML = `
    <input type="text" placeholder="Enter medicine name" class="med-input" />
    <button class="btn btn-danger btn-sm" onclick="removeField(this)" style="flex-shrink:0;" title="Remove">✕</button>`;
    list.appendChild(item);
    item.querySelector('input').focus();
}

function removeField(btn) {
    const items = document.querySelectorAll('.medicine-item');
    if (items.length <= 1) { btn.closest('.medicine-item').querySelector('input').value = ''; return; }
    btn.closest('.medicine-item').remove();
}

function clearMeds() {
    const list = document.getElementById('medicineList');
    list.innerHTML = `
    <div class="medicine-item">
      <input type="text" placeholder="e.g. Warfarin" class="med-input"/>
      <button class="btn btn-danger btn-sm" onclick="removeField(this)" style="flex-shrink:0;">✕</button>
    </div>
    <div class="medicine-item">
      <input type="text" placeholder="e.g. Aspirin" class="med-input"/>
      <button class="btn btn-danger btn-sm" onclick="removeField(this)" style="flex-shrink:0;">✕</button>
    </div>`;
    document.getElementById('resultSection').classList.add('hidden');
    document.getElementById('errorBox').classList.add('hidden');
}

async function checkPrescription() {
    const inputs = Array.from(document.querySelectorAll('.med-input'));
    const medicines = inputs.map(i => i.value.trim()).filter(v => v.length > 0);

    if (medicines.length === 0) { showError('Please enter at least one medicine name.'); return; }

    setLoading(true);
    document.getElementById('errorBox').classList.add('hidden');
    document.getElementById('resultSection').classList.add('hidden');

    try {
        const res = await fetch(`${API}/api/check-prescription`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ medicines })
        });
        const data = await res.json();
        if (!res.ok || data.error) { showError(data.error || 'Check failed.'); return; }
        renderResults(data);
    } catch (e) {
        showError('Cannot connect to the backend server. Make sure Flask is running on http://localhost:5000');
    } finally {
        setLoading(false);
    }
}

function setLoading(on) {
    const btn = document.getElementById('checkBtn');
    const icon = document.getElementById('checkIcon');
    const text = document.getElementById('checkText');
    const spinner = document.getElementById('spinner');
    btn.disabled = on;
    icon.classList.toggle('hidden', on);
    spinner.classList.toggle('hidden', !on);
    text.textContent = on ? 'Checking...' : 'Check Interactions';
}

function showError(msg) {
    const box = document.getElementById('errorBox');
    box.className = 'alert alert-error mt-2';
    box.innerHTML = `<span>⚠️</span><span>${msg}</span>`;
}

const STATUS_CONFIG = {
    safe: { icon: '✅', label: 'Safe', cls: 'badge-safe', boxCls: 'safe-box' },
    minor: { icon: '🟠', label: 'Minor', cls: 'badge-minor', color: 'var(--orange)' },
    caution: { icon: '⚠️', label: 'Caution', cls: 'badge-caution', color: 'var(--yellow)' },
    dangerous: { icon: '🚨', label: 'Dangerous', cls: 'badge-dangerous', color: 'var(--red)' },
};

function renderResults(data) {
    const section = document.getElementById('resultSection');
    const cfg = STATUS_CONFIG[data.overall_status] || STATUS_CONFIG.safe;
    const sevCls = { High: 'high', Moderate: 'moderate', Low: 'low' };

    let interactionHtml = '';
    if (data.interactions.length === 0) {
        interactionHtml = `<div class="safe-box"><span style="font-size:1.5rem">✅</span><div><div style="font-size:1rem;font-weight:700;">No Interactions Detected</div><div style="font-size:0.85rem;opacity:0.8;margin-top:2px;">No known drug-drug interactions found between the listed medicines.</div></div></div>`;
    } else {
        interactionHtml = data.interactions.map(item => {
            const cls = sevCls[item.severity] || 'low';
            const sevBadge = cls === 'high' ? 'badge-high' : cls === 'moderate' ? 'badge-moderate' : 'badge-minor';
            return `
        <div class="interaction-card ${cls}">
          <div class="interaction-title">
            <span>💊 ${item.drug_a}</span> <span style="opacity:0.5">+</span> <span>💊 ${item.drug_b}</span>
            <span class="badge ${sevBadge}">${item.severity} Severity</span>
          </div>
          <div class="interaction-warning">${item.warning}</div>
          <ul class="advice-list">
            ${item.safety_advice.map(a => `<li>${a}</li>`).join('')}
          </ul>
        </div>`;
        }).join('');
    }

    section.innerHTML = `
    <div class="section-heading" style="margin-bottom:1rem;">
      <span style="font-size:1.4rem;">📊</span>
      <h2 style="font-size:1.2rem;">Interaction Check Results</h2>
    </div>
    <div style="margin-bottom:1rem;padding:12px 16px;background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius-sm);display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <div style="font-size:0.875rem;color:var(--text-secondary);">
        Checked <strong style="color:var(--text-primary);">${data.medicines_checked.length}</strong> medicines ·
        Found <strong style="color:var(--text-primary);">${data.interaction_count}</strong> interaction(s)
      </div>
      <span class="badge ${cfg.cls}">${cfg.icon} ${data.overall_status.charAt(0).toUpperCase() + data.overall_status.slice(1)}</span>
    </div>
    <div class="result-card" style="margin-bottom:1rem;">
      <div style="font-size:0.9rem;font-weight:600;margin-bottom:0.5rem;">Summary</div>
      <div style="color:var(--text-secondary);font-size:0.875rem;">${data.summary}</div>
    </div>
    ${interactionHtml}
    <div class="alert alert-info mt-2" style="font-size:0.8rem;">
      ℹ️ This checker uses a curated rules database. Always consult your pharmacist or doctor for personalised prescription advice.
    </div>`;

    section.classList.remove('hidden');
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}
