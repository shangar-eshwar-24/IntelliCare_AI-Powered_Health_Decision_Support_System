const API = 'http://localhost:5000';

let selectedFile = null;
let currentTab = 'file';

function switchTab(tab) {
    currentTab = tab;
    document.getElementById('filePanel').classList.toggle('hidden', tab !== 'file');
    document.getElementById('textPanel').classList.toggle('hidden', tab !== 'text');
    document.getElementById('tabFile').className = tab === 'file' ? 'btn btn-primary btn-sm' : 'btn btn-secondary btn-sm';
    document.getElementById('tabText').className = tab === 'text' ? 'btn btn-primary btn-sm' : 'btn btn-secondary btn-sm';
    document.getElementById('resultSection').classList.add('hidden');
    document.getElementById('errorBox').classList.add('hidden');
}

function handleFile(input) {
    selectedFile = input.files[0];
    const status = document.getElementById('fileStatus');
    const btn = document.getElementById('uploadBtn');
    if (selectedFile) {
        const sizeMB = (selectedFile.size / 1024 / 1024).toFixed(2);
        status.className = 'alert alert-info mt-2';
        status.innerHTML = `<span>📎</span><span>Selected: <strong>${selectedFile.name}</strong> (${sizeMB} MB)</span>`;
        status.classList.remove('hidden');
        btn.disabled = false;
    } else {
        status.classList.add('hidden');
        btn.disabled = true;
    }
}

// Drag and drop
const zone = document.getElementById('uploadZone');
zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('drag-over'); });
zone.addEventListener('dragleave', () => zone.classList.remove('drag-over'));
zone.addEventListener('drop', e => {
    e.preventDefault();
    zone.classList.remove('drag-over');
    const dt = e.dataTransfer;
    if (dt.files.length) {
        document.getElementById('fileInput').files = dt.files;
        handleFile(document.getElementById('fileInput'));
    }
});

async function submitFile() {
    if (!selectedFile) { showError('Please select a file first.'); return; }
    const formData = new FormData();
    formData.append('file', selectedFile);

    setLoadingFile(true);
    document.getElementById('errorBox').classList.add('hidden');
    document.getElementById('resultSection').classList.add('hidden');

    try {
        const res = await fetch(`${API}/api/simplify-report`, { method: 'POST', body: formData });
        const data = await res.json();
        if (!res.ok || data.error) { showError(data.error || 'Simplification failed.', data.hint); return; }
        renderResults(data);
    } catch (e) {
        showError('Cannot connect to the backend server. Make sure Flask is running on http://localhost:5000');
    } finally {
        setLoadingFile(false);
    }
}

async function submitText() {
    const text = document.getElementById('reportText').value.trim();
    if (!text) { showError('Please paste some medical text first.'); return; }

    setLoadingText(true);
    document.getElementById('errorBox').classList.add('hidden');
    document.getElementById('resultSection').classList.add('hidden');

    try {
        const res = await fetch(`${API}/api/simplify-report`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });
        const data = await res.json();
        if (!res.ok || data.error) { showError(data.error || 'Simplification failed.', data.hint); return; }
        renderResults(data);
    } catch (e) {
        showError('Cannot connect to the backend server. Make sure Flask is running on http://localhost:5000');
    } finally {
        setLoadingText(false);
    }
}

function setLoadingFile(on) {
    const btn = document.getElementById('uploadBtn');
    const icon = document.getElementById('uploadIcon');
    const text = document.getElementById('uploadText');
    const spinner = document.getElementById('uploadSpinner');
    btn.disabled = on;
    icon.classList.toggle('hidden', on);
    spinner.classList.toggle('hidden', !on);
    text.textContent = on ? 'Simplifying...' : 'Simplify Report';
}

function setLoadingText(on) {
    const btn = document.getElementById('textBtn');
    const icon = document.getElementById('textIcon');
    const text = document.getElementById('textBtnText');
    const spinner = document.getElementById('textSpinner');
    btn.disabled = on;
    icon.classList.toggle('hidden', on);
    spinner.classList.toggle('hidden', !on);
    text.textContent = on ? 'Simplifying...' : 'Simplify Text';
}

function showError(msg, hint) {
    const box = document.getElementById('errorBox');
    box.className = 'alert alert-error mt-2';
    box.innerHTML = `<span>⚠️</span><div><div>${msg}</div>${hint ? `<div class="text-sm mt-1" style="opacity:0.8;">${hint}</div>` : ''}</div>`;
}

function renderResults(data) {
    const section = document.getElementById('resultSection');

    const abnormalHtml = data.abnormal_values.length === 0
        ? '<div style="color:var(--green);font-size:0.875rem;font-weight:600;">✅ No obvious abnormal values detected</div>'
        : data.abnormal_values.map(v => `
        <span class="abnormal-badge ${v.status === 'HIGH' ? 'abnormal-high' : 'abnormal-low'}">
          ${v.status === 'HIGH' ? '↑' : '↓'} ${v.name}: ${v.value} ${v.unit}
          <span style="opacity:0.7;font-weight:400;">(Normal: ${v.normal_range})</span>
        </span>`).join('');

    section.innerHTML = `
    <div class="section-heading" style="margin-bottom:1rem;">
      <span style="font-size:1.4rem">📊</span>
      <h2 style="font-size:1.2rem;">Report Analysis Results</h2>
    </div>
    <div class="result-card" style="margin-bottom:1rem;">
      <div style="font-size:0.95rem;font-weight:700;margin-bottom:0.75rem;">🔬 Abnormal Values Detected</div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;">${abnormalHtml}</div>
    </div>
    <div class="result-card" style="margin-bottom:1rem;">
      <div style="font-size:0.95rem;font-weight:700;margin-bottom:0.5rem;">📝 AI Summary <span class="text-muted text-sm">(simplified language)</span></div>
      <div style="font-size:0.9rem;color:var(--text-secondary);line-height:1.75;">${data.summary || 'No summary generated.'}</div>
    </div>
    <div class="report-columns">
      <div>
        <div style="font-size:0.85rem;font-weight:600;color:var(--text-muted);margin-bottom:0.5rem;">ORIGINAL TEXT</div>
        <div class="report-text-box">${escapeHtml(data.original_text)}</div>
      </div>
      <div>
        <div style="font-size:0.85rem;font-weight:600;color:var(--text-muted);margin-bottom:0.5rem;">SIMPLIFIED VERSION</div>
        <div class="report-text-box">${escapeHtml(data.simplified_text)}</div>
      </div>
    </div>
    <div class="alert alert-info mt-2" style="font-size:0.8rem;">
      ℹ️ OCR Available: ${data.ocr_available ? '✅ Yes' : '❌ No (install Tesseract)'} ·
      PDF Available: ${data.pdf_available ? '✅ Yes' : '❌ No (install pdfplumber)'} ·
      Characters extracted: ${data.char_count}
    </div>`;

    section.classList.remove('hidden');
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
