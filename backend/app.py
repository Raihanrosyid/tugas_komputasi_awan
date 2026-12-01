from datetime import datetime
from flask import Flask, jsonify, request

app = Flask(__name__)

# ==============================================================================
# IN-MEMORY STORAGE (JSON / DICT) — Tanpa Database (Sesuai Ketentuan Tugas 9 & 10)
# 3 Entitas Utama:
#   1. mahasiswa          -> Profil pengguna (Mahasiswa & Admin)
#   2. kegiatan           -> Katalog kegiatan & bobot poin TAK
#   3. kegiatan_tersimpan -> Relasi antara mahasiswa & kegiatan (Multi-Entity)
# ==============================================================================

DATA_STORE = {
    "mahasiswa": [
        {
            "nim": "1030126001",
            "nama": "Mahasiswa Demo",
            "prodi": "S1 Informatika",
            "kampus": "Bandung",
            "email": "nama@student.example.com",
            "password": "password123",
            "role": "mahasiswa",
            "tak_min": 60,
        },
        {
            "nim": "admin001",
            "nama": "Admin Kemahasiswaan",
            "prodi": "Direktorat Kemahasiswaan",
            "kampus": "Bandung",
            "email": "admin@telkomuniversity.ac.id",
            "password": "admin123",
            "role": "admin",
            "tak_min": 0,
        },
    ],
    "kegiatan": [
        {
            "id": "KEG-01",
            "judul": "Lomba Desain Poster Digital",
            "jenis": "Lomba/Kompetisi",
            "kategori_tak": "TAK Pilihan",
            "sumber": "Eksternal",
            "kampus": "Bandung",
            "fakultas": "Semua Fakultas",
            "penyelenggara": "BEM KEMA Telkom University",
            "status": "Buka",
            "poin": 15,
            "tanggal": "2026-12-18",
            "deskripsi": "Kompetisi desain poster digital bertema inovasi teknologi berkelanjutan tingkat nasional.",
            "tautan": "https://telkomuniversity.ac.id",
        },
        {
            "id": "KEG-02",
            "judul": "Open Recruitment HIMA Informatika 2027",
            "jenis": "Open Recruitment HIMA",
            "kategori_tak": "Organisasi",
            "sumber": "Internal",
            "kampus": "Bandung",
            "fakultas": "Informatika",
            "penyelenggara": "HIMA IF",
            "status": "Buka",
            "poin": 10,
            "tanggal": "2026-12-22",
            "deskripsi": "Pendaftaran pengurus baru Himpunan Mahasiswa S1 Informatika periode kepengurusan 2027.",
            "tautan": "https://telkomuniversity.ac.id",
        },
        {
            "id": "KEG-03",
            "judul": "Kuis Pekan 10 Komputasi Awan (LMS)",
            "jenis": "Kuis/Kegiatan LMS",
            "kategori_tak": "Non-TAK",
            "sumber": "Internal",
            "kampus": "Bandung",
            "fakultas": "Informatika",
            "penyelenggara": "FIF Telkom University",
            "status": "Buka",
            "poin": 0,
            "tanggal": "2026-12-10",
            "deskripsi": "Evaluasi pemahaman materi arsitektur cloud, load balancer, dan subnetting melalui CeLOE LMS.",
            "tautan": "https://lms.telkomuniversity.ac.id",
        },
        {
            "id": "KEG-04",
            "judul": "Open Recruitment UKM Fotografi",
            "jenis": "Open Recruitment UKM",
            "kategori_tak": "TAK Pilihan",
            "sumber": "Internal",
            "kampus": "Bandung",
            "fakultas": "Semua Fakultas",
            "penyelenggara": "UKM Fotografi Tel-U",
            "status": "Buka",
            "poin": 8,
            "tanggal": "2026-12-28",
            "deskripsi": "Rekrutmen anggota baru UKM Fotografi untuk pelatihan kamera, pameran, dan dokumentasi kampus.",
            "tautan": "https://telkomuniversity.ac.id",
        },
        {
            "id": "KEG-05",
            "judul": "Seminar Nasional Cloud & Distributed Systems",
            "jenis": "Seminar/Workshop",
            "kategori_tak": "TAK Wajib",
            "sumber": "Internal",
            "kampus": "Bandung",
            "fakultas": "Informatika",
            "penyelenggara": "Lab Komputasi Awan FIF",
            "status": "Buka",
            "poin": 12,
            "tanggal": "2026-12-20",
            "deskripsi": "Seminar nasional mengenai implementasi IaaS, PaaS, dan skalabilitas aplikasi modern di AWS.",
            "tautan": "https://telkomuniversity.ac.id",
        },
        {
            "id": "KEG-06",
            "judul": "Hackathon Smart Campus 2026",
            "jenis": "Lomba/Kompetisi",
            "kategori_tak": "TAK Pilihan",
            "sumber": "Eksternal",
            "kampus": "Jakarta",
            "fakultas": "Semua Fakultas",
            "penyelenggara": "Telkom Indonesia Digital",
            "status": "Segera Tutup",
            "poin": 20,
            "tanggal": "2026-12-15",
            "deskripsi": "Kompetisi pengembangan prototipe aplikasi berbasis cloud dalam 24 jam.",
            "tautan": "https://telkomuniversity.ac.id",
        },
    ],
    "kegiatan_tersimpan": [
        {
            "saved_id": "SAV-01",
            "nim": "1030126001",
            "kegiatan_id": "KEG-01",
            "status_klaim": "Disetujui",
            "created_at": "2026-12-01 09:00:00",
        }
    ],
}

COUNTERS = {
    "kegiatan": 6,
    "saved": 1,
}


# ==============================================================================
# CORS HEADERS (Agar Front-End statis bisa berkomunikasi via HTTP ke Back-End)
# ==============================================================================
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    return response


@app.route("/api/<path:subpath>", methods=["OPTIONS"])
def handle_options(subpath):
    return ("", 204)


# ==============================================================================
# HEALTH CHECK
# ==============================================================================
@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify(
        {
            "status": "ok",
            "service": "AktivU Backend API (Flask)",
            "storage": "in-memory dict (no database)",
            "entities": {
                "mahasiswa": len(DATA_STORE["mahasiswa"]),
                "kegiatan": len(DATA_STORE["kegiatan"]),
                "kegiatan_tersimpan": len(DATA_STORE["kegiatan_tersimpan"]),
            },
        }
    ), 200


# ==============================================================================
# AUTHENTICATION (Login & Register)
# ==============================================================================
@app.route("/api/auth/register", methods=["POST"])
def register():
    body = request.get_json(silent=True) or {}
    required = ["nama", "nim", "prodi", "kampus", "email", "password"]
    missing = [f for f in required if not str(body.get(f, "")).strip()]
    if missing:
        return jsonify({"error": f"Field wajib diisi: {', '.join(missing)}"}), 400

    if len(body["password"]) < 6:
        return jsonify({"error": "Kata sandi minimal 6 karakter."}), 400

    nim = str(body["nim"]).strip()
    email = str(body["email"]).strip().lower()

    for m in DATA_STORE["mahasiswa"]:
        if m["nim"] == nim or m["email"].lower() == email:
            return jsonify({"error": "NIM atau email sudah terdaftar."}), 409

    new_user = {
        "nim": nim,
        "nama": str(body["nama"]).strip(),
        "prodi": str(body["prodi"]).strip(),
        "kampus": str(body["kampus"]).strip(),
        "email": email,
        "password": body["password"],
        "role": "mahasiswa",
        "tak_min": 60,
    }
    DATA_STORE["mahasiswa"].append(new_user)

    safe_user = {k: v for k, v in new_user.items() if k != "password"}
    return jsonify({"message": "Akun berhasil dibuat.", "user": safe_user}), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    body = request.get_json(silent=True) or {}
    identifier = str(body.get("identifier", "")).strip().lower()
    password = str(body.get("password", ""))

    if not identifier or not password:
        return jsonify({"error": "NIM/Email dan kata sandi wajib diisi."}), 400

    for m in DATA_STORE["mahasiswa"]:
        if (m["nim"].lower() == identifier or m["email"].lower() == identifier) and m["password"] == password:
            safe_user = {k: v for k, v in m.items() if k != "password"}
            return jsonify({"message": "Login berhasil.", "user": safe_user}), 200

    return jsonify({"error": "NIM/Email atau kata sandi salah."}), 401


# ==============================================================================
# ENTITAS 1: MAHASISWA (CRUD)
# ==============================================================================
@app.route("/api/mahasiswa", methods=["GET"])
def get_all_mahasiswa():
    users = [{k: v for k, v in m.items() if k != "password"} for m in DATA_STORE["mahasiswa"]]
    return jsonify({"data": users, "total": len(users)}), 200


@app.route("/api/mahasiswa/<nim>", methods=["GET"])
def get_mahasiswa(nim):
    for m in DATA_STORE["mahasiswa"]:
        if m["nim"] == nim:
            return jsonify({"data": {k: v for k, v in m.items() if k != "password"}}), 200
    return jsonify({"error": "Mahasiswa tidak ditemukan."}), 404


@app.route("/api/mahasiswa/<nim>", methods=["PUT"])
def update_mahasiswa(nim):
    body = request.get_json(silent=True) or {}
    for m in DATA_STORE["mahasiswa"]:
        if m["nim"] == nim:
            for field in ["nama", "prodi", "kampus", "email", "tak_min"]:
                if field in body:
                    m[field] = body[field]
            return jsonify(
                {
                    "message": "Profil mahasiswa diperbarui.",
                    "data": {k: v for k, v in m.items() if k != "password"},
                }
            ), 200
    return jsonify({"error": "Mahasiswa tidak ditemukan."}), 404


@app.route("/api/mahasiswa/<nim>", methods=["DELETE"])
def delete_mahasiswa(nim):
    before = len(DATA_STORE["mahasiswa"])
    DATA_STORE["mahasiswa"] = [m for m in DATA_STORE["mahasiswa"] if m["nim"] != nim]
    if len(DATA_STORE["mahasiswa"]) == before:
        return jsonify({"error": "Mahasiswa tidak ditemukan."}), 404
    DATA_STORE["kegiatan_tersimpan"] = [
        s for s in DATA_STORE["kegiatan_tersimpan"] if s["nim"] != nim
    ]
    return jsonify({"message": f"Mahasiswa {nim} berhasil dihapus."}), 200


# ==============================================================================
# ENTITAS 2: KEGIATAN / KATALOG TAK (CRUD + Search & Filter)
# ==============================================================================
@app.route("/api/kegiatan", methods=["GET"])
def get_all_kegiatan():
    q = request.args.get("q", "").strip().lower()
    jenis = request.args.get("jenis", "").strip().lower()
    kategori = request.args.get("kategori", "").strip().lower()
    sumber = request.args.get("sumber", "").strip().lower()
    kampus = request.args.get("kampus", "").strip().lower()

    results = []
    for k in DATA_STORE["kegiatan"]:
        if q and q not in k["judul"].lower() and q not in k["deskripsi"].lower() and q not in k["penyelenggara"].lower():
            continue
        if jenis and jenis != "semua" and k["jenis"].lower() != jenis:
            continue
        if kategori and kategori != "semua" and k["kategori_tak"].lower() != kategori:
            continue
        if sumber and sumber != "semua" and k["sumber"].lower() != sumber:
            continue
        if kampus and kampus != "semua" and k["kampus"].lower() != kampus:
            continue
        results.append(k)

    return jsonify({"data": results, "total": len(results)}), 200


@app.route("/api/kegiatan/<keg_id>", methods=["GET"])
def get_kegiatan_detail(keg_id):
    for k in DATA_STORE["kegiatan"]:
        if k["id"] == keg_id:
            return jsonify({"data": k}), 200
    return jsonify({"error": "Kegiatan tidak ditemukan."}), 404


@app.route("/api/kegiatan", methods=["POST"])
def create_kegiatan():
    body = request.get_json(silent=True) or {}
    if not str(body.get("judul", "")).strip():
        return jsonify({"error": "Judul kegiatan wajib diisi."}), 400

    COUNTERS["kegiatan"] += 1
    new_item = {
        "id": f"KEG-{COUNTERS['kegiatan']:02d}",
        "judul": str(body["judul"]).strip(),
        "jenis": str(body.get("jenis", "Seminar/Workshop")).strip(),
        "kategori_tak": str(body.get("kategori_tak", "TAK Pilihan")).strip(),
        "sumber": str(body.get("sumber", "Internal")).strip(),
        "kampus": str(body.get("kampus", "Bandung")).strip(),
        "fakultas": str(body.get("fakultas", "Semua Fakultas")).strip(),
        "penyelenggara": str(body.get("penyelenggara", "Universitas Telkom")).strip(),
        "status": str(body.get("status", "Buka")).strip(),
        "poin": int(body.get("poin", 5)),
        "tanggal": str(body.get("tanggal", datetime.now().strftime("%Y-%m-%d"))),
        "deskripsi": str(body.get("deskripsi", "Kegiatan pengembangan mahasiswa.")).strip(),
        "tautan": str(body.get("tautan", "https://telkomuniversity.ac.id")).strip(),
    }
    DATA_STORE["kegiatan"].append(new_item)
    return jsonify({"message": "Kegiatan berhasil ditambahkan.", "data": new_item}), 201


@app.route("/api/kegiatan/<keg_id>", methods=["PUT"])
def update_kegiatan(keg_id):
    body = request.get_json(silent=True) or {}
    for k in DATA_STORE["kegiatan"]:
        if k["id"] == keg_id:
            for field in [
                "judul", "jenis", "kategori_tak", "sumber", "kampus",
                "fakultas", "penyelenggara", "status", "poin", "tanggal", "deskripsi", "tautan",
            ]:
                if field in body:
                    k[field] = int(body[field]) if field == "poin" else body[field]
            return jsonify({"message": "Kegiatan diperbarui.", "data": k}), 200
    return jsonify({"error": "Kegiatan tidak ditemukan."}), 404


@app.route("/api/kegiatan/<keg_id>", methods=["DELETE"])
def delete_kegiatan(keg_id):
    before = len(DATA_STORE["kegiatan"])
    DATA_STORE["kegiatan"] = [k for k in DATA_STORE["kegiatan"] if k["id"] != keg_id]
    if len(DATA_STORE["kegiatan"]) == before:
        return jsonify({"error": "Kegiatan tidak ditemukan."}), 404
    DATA_STORE["kegiatan_tersimpan"] = [
        s for s in DATA_STORE["kegiatan_tersimpan"] if s["kegiatan_id"] != keg_id
    ]
    return jsonify({"message": f"Kegiatan {keg_id} dihapus."}), 200


# ==============================================================================
# ENTITAS 3: KEGIATAN TERSIMPAN / KLAIM TAK (Multi-Entity CRUD + Summary IKK)
# Menggabungkan 3 Entitas: mahasiswa + kegiatan + kegiatan_tersimpan
# ==============================================================================
@app.route("/api/saved", methods=["GET"])
def get_saved_kegiatan():
    nim = request.args.get("nim", "").strip()
    mahasiswa_map = {m["nim"]: m for m in DATA_STORE["mahasiswa"]}
    kegiatan_map = {k["id"]: k for k in DATA_STORE["kegiatan"]}

    enriched = []
    total_poin_disetujui = 0
    total_poin_potensi = 0

    for s in DATA_STORE["kegiatan_tersimpan"]:
        if nim and s["nim"] != nim:
            continue
        keg = kegiatan_map.get(s["kegiatan_id"])
        mhs = mahasiswa_map.get(s["nim"])
        if not keg:
            continue

        item = {
            **s,
            "kegiatan": keg,
            "mahasiswa_nama": mhs["nama"] if mhs else s["nim"],
        }
        enriched.append(item)
        total_poin_potensi += keg["poin"]
        if s["status_klaim"] == "Disetujui":
            total_poin_disetujui += keg["poin"]

    tak_min = mahasiswa_map[nim]["tak_min"] if nim in mahasiswa_map else 60
    ikk = round(min(4.0, (total_poin_disetujui / tak_min) * 4), 2) if tak_min > 0 else 0.0
    sisa_poin = max(0, tak_min - total_poin_disetujui)

    return jsonify(
        {
            "data": enriched,
            "summary": {
                "total_tersimpan": len(enriched),
                "total_poin_disetujui": total_poin_disetujui,
                "total_poin_potensi": total_poin_potensi,
                "tak_min": tak_min,
                "sisa_poin": sisa_poin,
                "simulasi_ikk": ikk,
                "status_kelulusan": "Memenuhi Syarat TAK" if sisa_poin == 0 else f"Belum Memenuhi (Kurang {sisa_poin} Poin)",
            },
        }
    ), 200


@app.route("/api/saved", methods=["POST"])
def save_kegiatan():
    body = request.get_json(silent=True) or {}
    nim = str(body.get("nim", "")).strip()
    kegiatan_id = str(body.get("kegiatan_id", "")).strip()

    if not nim or not kegiatan_id:
        return jsonify({"error": "nim dan kegiatan_id wajib diisi."}), 400

    if not any(m["nim"] == nim for m in DATA_STORE["mahasiswa"]):
        return jsonify({"error": "Mahasiswa tidak ditemukan."}), 404
    if not any(k["id"] == kegiatan_id for k in DATA_STORE["kegiatan"]):
        return jsonify({"error": "Kegiatan tidak ditemukan."}), 404

    for s in DATA_STORE["kegiatan_tersimpan"]:
        if s["nim"] == nim and s["kegiatan_id"] == kegiatan_id:
            return jsonify({"error": "Kegiatan sudah tersimpan sebelumnya."}), 409

    COUNTERS["saved"] += 1
    new_saved = {
        "saved_id": f"SAV-{COUNTERS['saved']:02d}",
        "nim": nim,
        "kegiatan_id": kegiatan_id,
        "status_klaim": "Baru",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    DATA_STORE["kegiatan_tersimpan"].append(new_saved)
    return jsonify({"message": "Kegiatan berhasil disimpan.", "data": new_saved}), 201


@app.route("/api/saved/<saved_id>", methods=["PUT"])
def update_saved_status(saved_id):
    body = request.get_json(silent=True) or {}
    status = str(body.get("status_klaim", "")).strip()
    if status not in ["Baru", "Disetujui", "Ditolak"]:
        return jsonify({"error": "Status harus 'Baru', 'Disetujui', atau 'Ditolak'."}), 400

    for s in DATA_STORE["kegiatan_tersimpan"]:
        if s["saved_id"] == saved_id:
            s["status_klaim"] = status
            return jsonify({"message": f"Status klaim diubah menjadi {status}.", "data": s}), 200
    return jsonify({"error": "Data simpanan tidak ditemukan."}), 404


@app.route("/api/saved/<saved_id>", methods=["DELETE"])
def delete_saved_kegiatan(saved_id):
    before = len(DATA_STORE["kegiatan_tersimpan"])
    DATA_STORE["kegiatan_tersimpan"] = [
        s for s in DATA_STORE["kegiatan_tersimpan"] if s["saved_id"] != saved_id
    ]
    if len(DATA_STORE["kegiatan_tersimpan"]) == before:
        return jsonify({"error": "Data simpanan tidak ditemukan."}), 404
    return jsonify({"message": f"Kegiatan tersimpan {saved_id} berhasil dihapus."}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
