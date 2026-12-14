const API_BASE = "http://127.0.0.1:5000/api";

// Daftar view yang valid untuk navigasi SPA + sinkronisasi URL hash
const VALID_VIEWS = ["beranda", "kegiatan-saya", "admin", "anggota", "login", "register"];
const DEFAULT_VIEW = "beranda";

let currentUser = loadStoredUser();

// ==============================================================================
// UTILITAS UI & HTTP HELPER
// ==============================================================================
function loadStoredUser() {
  try {
    return JSON.parse(localStorage.getItem("aktivu_user") || "null");
  } catch (err) {
    // Data localStorage rusak / tidak dapat diakses -> anggap belum login
    return null;
  }
}

function showToast(message) {
  const toast = document.getElementById("toast");
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 3000);
}

async function apiRequest(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const payload = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(payload.error || `HTTP Error ${res.status}`);
  }
  return payload;
}

// ==============================================================================
// NAVIGASI SPA + SINKRONISASI URL HASH (#beranda, #anggota, dst.)
// ==============================================================================
function getViewFromHash() {
  const hash = decodeURIComponent(window.location.hash.replace(/^#\/?/, "")).trim();
  return VALID_VIEWS.includes(hash) ? hash : DEFAULT_VIEW;
}

function syncHash(viewId, replace = false) {
  const newHash = `#${viewId}`;
  if (window.location.hash === newHash) return;
  try {
    if (replace) {
      history.replaceState(null, "", newHash);
    } else {
      history.pushState(null, "", newHash);
    }
  } catch (err) {
    // Fallback untuk lingkungan yang membatasi History API
    window.location.hash = newHash;
  }
}

function navigate(viewId, options = {}) {
  if (!VALID_VIEWS.includes(viewId)) viewId = DEFAULT_VIEW;

  document.querySelectorAll(".view-section").forEach((el) => el.classList.remove("active"));
  document.querySelectorAll(".nav-link").forEach((el) => el.classList.remove("active"));

  const target = document.getElementById(`view-${viewId}`);
  if (target) target.classList.add("active");

  const activeBtn = document.querySelector(`.nav-link[data-view="${viewId}"]`);
  if (activeBtn) activeBtn.classList.add("active");

  syncHash(viewId, options.replace === true);
  window.scrollTo({ top: 0, behavior: "smooth" });

  if (viewId === "beranda") loadKegiatan();
  if (viewId === "kegiatan-saya") loadSavedKegiatan();
  if (viewId === "admin") loadAdminDashboard();
  // View "anggota", "login", dan "register" bersifat statis (tidak butuh backend)
}

// Tombol Back/Forward browser & perubahan hash manual pada URL
window.addEventListener("hashchange", () => {
  navigate(getViewFromHash(), { replace: true });
});

function renderAuthNav() {
  const nav = document.getElementById("nav-actions");
  if (currentUser) {
    nav.innerHTML = `
      <span class="user-pill">${currentUser.nama} (${currentUser.nim})</span>
      <button class="btn btn-outline btn-sm" onclick="handleLogout()">Keluar</button>
    `;
  } else {
    nav.innerHTML = `
      <button class="btn btn-outline btn-sm" onclick="navigate('login')">Masuk</button>
      <button class="btn btn-primary btn-sm" onclick="navigate('register')">Daftar</button>
    `;
  }
}

async function checkApiHealth() {
  const dot = document.getElementById("api-dot");
  const text = document.getElementById("api-status-text");
  try {
    const res = await apiRequest("/health");
    dot.className = "dot online";
    text.textContent = `Backend HTTP Online (${res.entities.kegiatan} kegiatan)`;
  } catch (err) {
    dot.className = "dot offline";
    text.textContent = "Backend HTTP Offline — Jalankan: python backend/app.py";
  }
}

// ==============================================================================
// BERANDA: GET /api/kegiatan & POST /api/saved
// ==============================================================================
async function loadKegiatan() {
  const grid = document.getElementById("kegiatan-grid");
  const countEl = document.getElementById("kegiatan-count");

  const params = new URLSearchParams({
    q: document.getElementById("search-input").value.trim(),
    jenis: document.getElementById("filter-jenis").value,
    kategori: document.getElementById("filter-kategori").value,
    sumber: document.getElementById("filter-sumber").value,
    kampus: document.getElementById("filter-kampus").value,
  });

  try {
    const { data, total } = await apiRequest(`/kegiatan?${params.toString()}`);
    countEl.textContent = `${total} kegiatan`;

    if (data.length === 0) {
      grid.innerHTML = `<div class="notice-box" style="grid-column:1/-1;">Tidak ada kegiatan yang cocok dengan filter.</div>`;
      return;
    }

    grid.innerHTML = data
      .map(
        (k) => `
      <article class="card">
        <div class="card-banner">
          <div>
            <div class="card-tag">${k.jenis}</div>
            <div style="font-size:0.78rem;color:var(--text-muted);">${k.kategori_tak} • ${k.sumber}</div>
          </div>
          <span class="poin-pill">${k.poin} Poin</span>
        </div>
        <div class="card-body">
          <h3 class="card-title">${k.judul}</h3>
          <p class="card-desc">${k.deskripsi}</p>
          <div class="card-meta">
            <span>🏛 ${k.penyelenggara}</span>
            <span>📍 ${k.kampus}</span>
            <span>📅 ${k.tanggal}</span>
          </div>
        </div>
        <div class="card-footer">
          <span style="font-size:0.78rem;color:var(--text-muted);">Status: <strong>${k.status}</strong></span>
          <button class="btn btn-primary btn-sm" onclick="handleSaveKegiatan('${k.id}')">Simpan Kegiatan</button>
        </div>
      </article>
    `
      )
      .join("");
  } catch (err) {
    countEl.textContent = "Gagal memuat";
    grid.innerHTML = `<div class="notice-box" style="grid-column:1/-1;">Tidak dapat terhubung ke Backend Flask (${API_BASE}). Pastikan server Python sudah berjalan.</div>`;
  }
}

function resetFilters() {
  document.getElementById("search-input").value = "";
  document.getElementById("filter-jenis").value = "semua";
  document.getElementById("filter-kategori").value = "semua";
  document.getElementById("filter-sumber").value = "semua";
  document.getElementById("filter-kampus").value = "semua";
  loadKegiatan();
}

async function handleSaveKegiatan(kegiatanId) {
  if (!currentUser) {
    showToast("Silakan masuk terlebih dahulu untuk menyimpan kegiatan.");
    navigate("login");
    return;
  }
  try {
    await apiRequest("/saved", {
      method: "POST",
      body: JSON.stringify({ nim: currentUser.nim, kegiatan_id: kegiatanId }),
    });
    showToast("Kegiatan berhasil disimpan ke daftar Kegiatan Saya!");
  } catch (err) {
    showToast(err.message);
  }
}

// ==============================================================================
// KEGIATAN SAYA: GET /api/saved & DELETE /api/saved/<id>
// ==============================================================================
async function loadSavedKegiatan() {
  const notice = document.getElementById("saved-auth-notice");
  const content = document.getElementById("saved-content");

  if (!currentUser) {
    notice.style.display = "block";
    content.style.display = "none";
    return;
  }

  notice.style.display = "none";
  content.style.display = "block";

  try {
    const { data, summary } = await apiRequest(`/saved?nim=${encodeURIComponent(currentUser.nim)}`);

    document.getElementById("summary-stats").innerHTML = `
      <div class="stat-card">
        <div class="stat-label">Total Poin TAK Disetujui</div>
        <div class="stat-value">${summary.total_poin_disetujui} / ${summary.tak_min}</div>
        <div class="stat-sub">Potensi total tersimpan: ${summary.total_poin_potensi} poin</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Simulasi Nilai IKK</div>
        <div class="stat-value">${summary.simulasi_ikk.toFixed(2)}</div>
        <div class="stat-sub">Rumus: (Poin Disetujui / Target) × 4</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Status Syarat Yudisium</div>
        <div class="stat-value" style="font-size:1.1rem;margin-top:0.55rem;">${summary.status_kelulusan}</div>
        <div class="stat-sub">Total kegiatan tersimpan: ${summary.total_tersimpan}</div>
      </div>
    `;

    const tbody = document.getElementById("saved-table-body");
    if (data.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:1.5rem;">Belum ada kegiatan tersimpan. Jelajahi Beranda untuk menyimpan kegiatan.</td></tr>`;
      return;
    }

    tbody.innerHTML = data
      .map(
        (item) => `
      <tr>
        <td><code>${item.saved_id}</code></td>
        <td><strong>${item.kegiatan.judul}</strong><br /><span style="font-size:0.8rem;color:var(--text-muted);">${item.kegiatan.penyelenggara}</span></td>
        <td>${item.kegiatan.kategori_tak}</td>
        <td><strong>${item.kegiatan.poin}</strong></td>
        <td><span class="status-badge status-${item.status_klaim}">${item.status_klaim}</span></td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="handleDeleteSaved('${item.saved_id}')">Hapus</button>
        </td>
      </tr>
    `
      )
      .join("");
  } catch (err) {
    document.getElementById("summary-stats").innerHTML = "";
    document.getElementById("saved-table-body").innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:1.5rem;">Backend Flask offline — data kegiatan tersimpan belum dapat dimuat.</td></tr>`;
    showToast(err.message === "Failed to fetch" ? "Backend Flask sedang offline." : err.message);
  }
}

async function handleDeleteSaved(savedId) {
  try {
    await apiRequest(`/saved/${savedId}`, { method: "DELETE" });
    showToast("Kegiatan dihapus dari daftar simpanan.");
    loadSavedKegiatan();
  } catch (err) {
    showToast(err.message);
  }
}

// ==============================================================================
// DASHBOARD ADMIN: POST/DELETE /api/kegiatan & PUT /api/saved/<id>
// ==============================================================================
async function loadAdminDashboard() {
  try {
    const [kegRes, savedRes] = await Promise.all([apiRequest("/kegiatan"), apiRequest("/saved")]);

    const savedBody = document.getElementById("admin-saved-body");
    savedBody.innerHTML = savedRes.data.length
      ? savedRes.data
        .map(
          (s) => `
        <tr>
          <td><code>${s.saved_id}</code></td>
          <td>${s.mahasiswa_nama} (${s.nim})</td>
          <td>${s.kegiatan.judul}</td>
          <td>${s.kegiatan.poin}</td>
          <td><span class="status-badge status-${s.status_klaim}">${s.status_klaim}</span></td>
          <td style="display:flex;gap:0.4rem;">
            <button class="btn btn-primary btn-sm" onclick="handleVerifySaved('${s.saved_id}', 'Disetujui')">Setujui</button>
            <button class="btn btn-outline btn-sm" onclick="handleVerifySaved('${s.saved_id}', 'Ditolak')">Tolak</button>
          </td>
        </tr>
      `
        )
        .join("")
      : `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);">Belum ada pengajuan mahasiswa.</td></tr>`;

    const kegBody = document.getElementById("admin-kegiatan-body");
    kegBody.innerHTML = kegRes.data
      .map(
        (k) => `
      <tr>
        <td><code>${k.id}</code></td>
        <td>${k.judul}</td>
        <td>${k.kategori_tak}</td>
        <td>${k.poin}</td>
        <td><button class="btn btn-outline btn-sm" onclick="handleDeleteKegiatan('${k.id}')">Hapus</button></td>
      </tr>
    `
      )
      .join("");
  } catch (err) {
    document.getElementById("admin-saved-body").innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-muted);">Backend Flask offline — data klaim belum dapat dimuat.</td></tr>`;
    document.getElementById("admin-kegiatan-body").innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--text-muted);">Backend Flask offline — katalog kegiatan belum dapat dimuat.</td></tr>`;
    showToast("Gagal memuat data admin. Pastikan backend Flask berjalan.");
  }
}

async function handleCreateKegiatan(event) {
  event.preventDefault();
  try {
    await apiRequest("/kegiatan", {
      method: "POST",
      body: JSON.stringify({
        judul: document.getElementById("admin-judul").value,
        jenis: document.getElementById("admin-jenis").value,
        kategori_tak: document.getElementById("admin-kategori").value,
        poin: Number(document.getElementById("admin-poin").value),
        penyelenggara: document.getElementById("admin-penyelenggara").value,
      }),
    });
    event.target.reset();
    showToast("Kegiatan baru berhasil ditambahkan via HTTP POST!");
    loadAdminDashboard();
    checkApiHealth();
  } catch (err) {
    showToast(err.message);
  }
}

async function handleDeleteKegiatan(kegId) {
  try {
    await apiRequest(`/kegiatan/${kegId}`, { method: "DELETE" });
    showToast(`Kegiatan ${kegId} berhasil dihapus.`);
    loadAdminDashboard();
    checkApiHealth();
  } catch (err) {
    showToast(err.message);
  }
}

async function handleVerifySaved(savedId, status) {
  try {
    await apiRequest(`/saved/${savedId}`, {
      method: "PUT",
      body: JSON.stringify({ status_klaim: status }),
    });
    showToast(`Status ${savedId} diubah menjadi ${status}.`);
    loadAdminDashboard();
  } catch (err) {
    showToast(err.message);
  }
}

// ==============================================================================
// AUTH HANDLERS: POST /api/auth/login & POST /api/auth/register
// ==============================================================================
async function handleLogin(event) {
  event.preventDefault();
  try {
    const res = await apiRequest("/auth/login", {
      method: "POST",
      body: JSON.stringify({
        identifier: document.getElementById("login-identifier").value,
        password: document.getElementById("login-password").value,
      }),
    });
    currentUser = res.user;
    localStorage.setItem("aktivu_user", JSON.stringify(currentUser));
    renderAuthNav();
    showToast(`Selamat datang, ${currentUser.nama}!`);
    navigate(currentUser.role === "admin" ? "admin" : "kegiatan-saya");
  } catch (err) {
    showToast(err.message === "Failed to fetch" ? "Backend Flask sedang offline. Login belum dapat diproses." : err.message);
  }
}

async function handleRegister(event) {
  event.preventDefault();
  try {
    const res = await apiRequest("/auth/register", {
      method: "POST",
      body: JSON.stringify({
        nama: document.getElementById("reg-nama").value,
        nim: document.getElementById("reg-nim").value,
        prodi: document.getElementById("reg-prodi").value,
        kampus: document.getElementById("reg-kampus").value,
        email: document.getElementById("reg-email").value,
        password: document.getElementById("reg-password").value,
      }),
    });
    currentUser = res.user;
    localStorage.setItem("aktivu_user", JSON.stringify(currentUser));
    renderAuthNav();
    showToast("Akun berhasil dibuat & otomatis login!");
    navigate("beranda");
  } catch (err) {
    showToast(err.message === "Failed to fetch" ? "Backend Flask sedang offline. Pendaftaran belum dapat diproses." : err.message);
  }
}

function handleLogout() {
  currentUser = null;
  try {
    localStorage.removeItem("aktivu_user");
  } catch (err) {
    // abaikan jika localStorage tidak tersedia
  }
  renderAuthNav();
  showToast("Kamu telah keluar dari akun.");
  navigate("beranda");
}

// INIT
document.addEventListener("DOMContentLoaded", () => {
  renderAuthNav();
  checkApiHealth();
  // Buka view sesuai URL hash (mis. /#anggota) saat pertama kali dimuat / di-refresh
  navigate(getViewFromHash(), { replace: true });
});