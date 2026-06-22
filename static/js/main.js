// ===== STATE =====
let kamusPage  = 1;
let kamusQuery = '';
let searchTimer = null;
let arahAktif  = 'id-mg'; // 'id-mg' | 'mg-id'

// ===== INIT =====
window.onload = () => {
  loadStats();
  loadKamus();
  document.getElementById('input-kalimat').addEventListener('keydown', e => {
    if (e.ctrlKey && e.key === 'Enter') doTranslate();
  });
};

// ===== STATS =====
async function loadStats() {
  try {
    const res  = await fetch('/api/stats');
    const data = await res.json();
    document.getElementById('stat-bar').innerHTML =
      `Kamus berisi <span>${data.total_kata.toLocaleString()}</span> entri kata`;
  } catch {
    document.getElementById('stat-bar').textContent = 'Gagal memuat statistik';
  }
}

// ===== TABS =====
function switchTab(name, el) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  el.classList.add('active');
  if (name === 'kamus') loadKamus();
}

// ===== DIRECTION TOGGLE =====
function setArah(arah) {
  arahAktif = arah;

  document.getElementById('btn-dir-id-mg').classList.toggle('active', arah === 'id-mg');
  document.getElementById('btn-dir-mg-id').classList.toggle('active', arah === 'mg-id');

  if (arah === 'id-mg') {
    document.getElementById('label-from').textContent  = 'Bahasa Indonesia';
    document.getElementById('label-to').textContent    = 'Bahasa Manggarai';
    document.getElementById('label-input').textContent = 'Masukkan kalimat Bahasa Indonesia:';
    document.getElementById('input-kalimat').placeholder = 'Contoh: saya sudah makan\nContoh: kamu makan malam kan';
    document.getElementById('th-from').textContent = 'Indonesia';
    document.getElementById('th-to').textContent   = 'Manggarai';
  } else {
    document.getElementById('label-from').textContent  = 'Bahasa Manggarai';
    document.getElementById('label-to').textContent    = 'Bahasa Indonesia';
    document.getElementById('label-input').textContent = 'Masukkan kalimat Bahasa Manggarai:';
    document.getElementById('input-kalimat').placeholder = 'Contoh: aku puli hang\nContoh: hau hang wie ko';
    document.getElementById('th-from').textContent = 'Manggarai';
    document.getElementById('th-to').textContent   = 'Indonesia';
  }

  clearAll();
}

// ===== TRANSLATE =====
async function doTranslate() {
  const kalimat = document.getElementById('input-kalimat').value.trim();
  if (!kalimat) return;

  const btn = document.getElementById('btn-translate');
  btn.innerHTML = '<span class="spinner"></span>Menerjemahkan...';
  btn.disabled  = true;

  document.getElementById('result-box').style.display = 'none';
  document.getElementById('error-box').style.display  = 'none';

  const endpoint = arahAktif === 'id-mg' ? '/api/translate' : '/api/translate-reverse';

  try {
    const res  = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ kalimat })
    });
    const data = await res.json();

    if (data.success) {
      showResult(data);
    } else {
      showError(data.error);
    }
  } catch {
    showError('Tidak dapat terhubung ke server. Pastikan Flask berjalan.');
  }

  btn.innerHTML = '⚡ Terjemahkan';
  btn.disabled  = false;
}

function showResult(data) {
  document.getElementById('result-text').textContent = data.hasil;

  const badge = document.getElementById('tipe-kalimat-badge');
  if (data.tipe_kalimat === 'POHON_KALIMAT_TANYA') {
    badge.textContent = '❓ Kalimat Tanya';
    badge.className   = 'pill pill-yellow';
  } else {
    badge.textContent = '📢 Kalimat Berita';
    badge.className   = 'pill pill-green';
  }

  const tbody = document.getElementById('token-tbody');
  tbody.innerHTML = '';
  data.tokens.forEach((t, i) => {
    const tagClass = t.kategori === 'PARTIKEL_TANYA' ? 'tag-q'
                   : t.kategori === 'TAM_TANYA'      ? 'tag-t'
                   : 'tag-u';
    tbody.innerHTML += `
      <tr>
        <td>${i + 1}</td>
        <td>${t.kata_asal}</td>
        <td><strong>${t.arti}</strong></td>
        <td><span class="tag ${tagClass}">${t.kategori}</span></td>
      </tr>`;
  });

  document.getElementById('result-box').style.display = 'block';
}

function showError(msg) {
  const box = document.getElementById('error-box');
  box.textContent    = '⚠️ ' + msg;
  box.style.display  = 'block';
}

function clearAll() {
  document.getElementById('input-kalimat').value      = '';
  document.getElementById('result-box').style.display = 'none';
  document.getElementById('error-box').style.display  = 'none';
  document.getElementById('input-kalimat').focus();
}

// ===== KAMUS =====
function debounceSearch() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    kamusPage  = 1;
    kamusQuery = document.getElementById('kamus-search').value;
    loadKamus();
  }, 350);
}

function doSearchKamus() {
  kamusPage  = 1;
  kamusQuery = document.getElementById('kamus-search').value;
  loadKamus();
}

async function loadKamus() {
  const grid = document.getElementById('kamus-grid');
  const info = document.getElementById('kamus-info');
  grid.innerHTML = '<p style="color:var(--muted);font-size:.9rem;">Memuat...</p>';

  try {
    const url  = `/api/kamus?page=${kamusPage}&q=${encodeURIComponent(kamusQuery)}`;
    const res  = await fetch(url);
    const data = await res.json();

    if (data.items.length === 0) {
      grid.innerHTML = '<p style="color:var(--muted);font-size:.9rem;">Kata tidak ditemukan.</p>';
      info.textContent = '';
      document.getElementById('pagination').innerHTML = '';
      return;
    }

    info.textContent = `Menampilkan ${data.items.length} dari ${data.total.toLocaleString()} entri`;

    grid.innerHTML = data.items.map(item => {
      const trans = (item.manggarai_text || '').replace(';', '').split(',')[0].trim();
      return `
        <div class="kamus-card">
          <div class="word">${item.headword || '—'}</div>
          <div class="trans">${trans || '—'}</div>
        </div>`;
    }).join('');

    renderPagination(data.page, data.total_pages);
  } catch {
    grid.innerHTML = '<p style="color:var(--error);">Gagal memuat kamus.</p>';
  }
}

function renderPagination(current, total) {
  const pg = document.getElementById('pagination');
  if (total <= 1) { pg.innerHTML = ''; return; }

  pg.innerHTML = `
    <button onclick="goPage(${current - 1})" ${current === 1 ? 'disabled' : ''}>← Prev</button>
    <span class="page-info">Hal ${current} / ${total}</span>
    <button onclick="goPage(${current + 1})" ${current === total ? 'disabled' : ''}>Next →</button>
  `;
}

function goPage(p) {
  kamusPage = p;
  loadKamus();
  document.getElementById('tab-kamus').scrollIntoView({ behavior: 'smooth' });
}
