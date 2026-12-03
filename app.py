import os
import sqlite3
from datetime import datetime, time
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).parent
ASSET_DIR = APP_DIR / "assets"
DB_PATH = os.environ.get("DB_PATH", str(APP_DIR / "vote_campus.db"))


CANDIDATES = [
    {
        "no": 1,
        "name": "Bintang Mahendra Kusuma",
        "university": "Universitas Negeri Surabaya",
        "photo": "Bintang_unesa.jpeg",
        "vision": "Mewujudkan lingkungan kampus yang kolaboratif, inklusif, dan memberi ruang bagi setiap mahasiswa untuk berkembang.",
        "solution": "Membuka program kolaborasi antarkampus, memperluas akses informasi lomba dan beasiswa, serta menyediakan forum aspirasi mahasiswa yang ditindaklanjuti secara berkala.",
    },
    {
        "no": 2,
        "name": "Lisa Maharani Wijaya",
        "university": "Universitas Brawijaya",
        "photo": "Lisa_ub.jpeg",
        "vision": "Membangun ekosistem mahasiswa yang inovatif, peduli, dan aktif berkontribusi bagi masyarakat.",
        "solution": "Mengadakan proyek sosial lintas universitas, mentoring pengembangan karier, dan wadah kolaborasi untuk ide serta inovasi mahasiswa.",
    },
    {
        "no": 3,
        "name": "Aulia Nur Azizah",
        "university": "Universitas Airlangga",
        "photo": "Aulia_unair.jpeg",
        "vision": "Mendorong komunitas mahasiswa yang sehat, setara, dan saling mendukung dalam bidang akademik maupun nonakademik.",
        "solution": "Mengembangkan peer-support, kegiatan kesehatan mental dan kesejahteraan mahasiswa, serta ruang kegiatan yang ramah untuk seluruh komunitas kampus.",
    },
    {
        "no": 4,
        "name": "Juno Bagaskara Putra",
        "university": "Institut Teknologi Sepuluh Nopember (ITS)",
        "photo": "Juno_its.jpeg",
        "vision": "Menghubungkan kreativitas, teknologi, dan kolaborasi untuk menghadirkan solusi nyata bagi tantangan mahasiswa.",
        "solution": "Membuat platform informasi kegiatan kampus, mendorong hackathon/proyek lintas disiplin, dan mempertemukan mahasiswa dengan mentor industri.",
    },
]


DEFAULT_PRODUCTS = [
    ("Paket Starter", 5000, 1, "ballot", "1 hak suara untuk ikut menentukan pilihan."),
    ("Paket Supporter", 20000, 5, "ballot", "5 hak suara dalam satu paket."),
    ("Paket Campus", 35000, 10, "ballot", "10 hak suara untuk mendukung pilihanmu."),
    ("Merchandise + Vote", 50000, 2, "produk", "Paket merchandise demo dengan 2 hak suara."),
]

st.set_page_config(
    page_title="Vote Campus",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
:root {
  --bg-primary:#7A1624;
  --accent-button:#F4BA41;
  --accent-layer:#B84A58;
  --text-white:#FFFFFF;
  --text-muted:#F2DCE0;
  --text-dark:#380A11;
}
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:#fff9f7; color:var(--text-dark); }
.block-container { max-width:1180px; padding-top:1.2rem; padding-bottom:3rem; }
header[data-testid="stHeader"] { background:transparent; }
#MainMenu, footer {visibility:hidden;}
.brand {font-family:'Plus Jakarta Sans';font-weight:800;font-size:1.25rem;color:var(--bg-primary);}
.brand span {color:#d28b19;}
.hero {
  background:linear-gradient(120deg,#7A1624 0%,#9f2e3e 58%,#B84A58 100%);
  color:white; border-radius:26px; padding:38px 42px; margin:8px 0 24px 0;
  box-shadow:0 16px 40px rgba(122,22,36,.16);
}
.hero h1 {font-family:'Plus Jakarta Sans';font-size:clamp(2rem,4vw,3.3rem);line-height:1.12;margin:8px 0 12px 0;color:#fff;}
.hero p {color:#f8e7e9;font-size:1.03rem;max-width:680px;}
.eyebrow {text-transform:uppercase;letter-spacing:2px;font-size:.72rem;font-weight:800;color:#f8d68b;}
.section-title {font-family:'Plus Jakarta Sans';font-weight:800;color:#380A11;font-size:1.55rem;margin:24px 0 4px;}
.section-sub {color:#916d72;margin-bottom:18px;}
.candidate-card {
 background:#fff;border:1px solid #f0dfe1;border-radius:20px;padding:14px;
 box-shadow:0 8px 24px rgba(56,10,17,.055);height:100%;
}
.candidate-card img {width:100%;height:245px;object-fit:cover;border-radius:14px;background:#f8e9eb;}
.candidate-no {display:inline-block;background:#faedcf;color:#75490a;padding:5px 10px;border-radius:30px;font-size:.75rem;font-weight:800;margin:12px 0 8px;}
.candidate-name {font-family:'Plus Jakarta Sans';font-weight:800;font-size:1.08rem;color:#380A11;line-height:1.3;}
.candidate-campus {font-size:.83rem;color:#916d72;margin:5px 0 12px;}
.info-box {background:#fff;border:1px solid #f0dfe1;border-radius:16px;padding:17px 18px;margin:10px 0;}
.info-box b {color:#7A1624;}
.metric-box {background:#fff;border:1px solid #f0dfe1;border-radius:16px;padding:18px;}
.metric-label {font-size:.8rem;color:#916d72;}
.metric-value {font-family:'Plus Jakarta Sans';font-size:1.7rem;font-weight:800;color:#7A1624;}
.login-wrap {background:linear-gradient(135deg,#7A1624,#B84A58);border-radius:24px;padding:28px;color:white;}
.login-wrap h1 {color:white;font-family:'Plus Jakarta Sans';}
div.stButton > button[kind="primary"] {background:#F4BA41;color:#380A11;border:0;border-radius:12px;font-weight:800;min-height:44px;}
div.stButton > button[kind="secondary"] {border:1px solid #e7c8cc;border-radius:12px;color:#7A1624;font-weight:700;min-height:42px;}
div.stButton > button:hover {border-color:#F4BA41;color:#7A1624;}
.stTextInput input,.stNumberInput input {border-radius:10px;}
hr {border-color:#f0dfe1;}
.small-muted {font-size:.82rem;color:#916d72;}
.footer {text-align:center;color:#a8878c;font-size:.8rem;padding:28px 0 4px;}
div[data-testid="stAlert"] {border-radius:12px;}
</style>
""", unsafe_allow_html=True)


# ---------- Database ----------
def get_conn():
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


def query(sql, params=()):
    with get_conn() as c:
        return [dict(r) for r in c.execute(sql, params).fetchall()]


def execute(sql, params=()):
    with get_conn() as c:
        c.execute(sql, params)


def init_db():
    with get_conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS setting(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS candidate(
            id INTEGER PRIMARY KEY AUTOINCREMENT, no INTEGER, name TEXT,
            photo TEXT, vision TEXT, university TEXT DEFAULT '', solution TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS product(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, price INTEGER,
            ballots INTEGER, kind TEXT, description TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS trx(
            id TEXT PRIMARY KEY, user TEXT, product_id INTEGER, item TEXT,
            qty INTEGER, amount INTEGER, status TEXT, created_at TEXT, paid_at TEXT
        );
        CREATE TABLE IF NOT EXISTS ballot(
            id TEXT PRIMARY KEY, trx_id TEXT NOT NULL REFERENCES trx(id),
            user TEXT, used INTEGER DEFAULT 0, cand_id INTEGER, used_at TEXT
        );
        """)
        # Migrate an older database without losing its product/transaction tables.
        cols = {r[1] for r in c.execute("PRAGMA table_info(candidate)")}
        if "university" not in cols:
            c.execute("ALTER TABLE candidate ADD COLUMN university TEXT DEFAULT ''")
        if "solution" not in cols:
            c.execute("ALTER TABLE candidate ADD COLUMN solution TEXT DEFAULT ''")
        pcols = {r[1] for r in c.execute("PRAGMA table_info(product)")}
        if "description" not in pcols:
            c.execute("ALTER TABLE product ADD COLUMN description TEXT DEFAULT ''")

        defaults = {
            "title": "Vote Campus 2026",
            "start": "2026-12-01T00:00",
            "end": "2026-12-31T23:59",
            "open": "1",
        }
        for k, v in defaults.items():
            c.execute("INSERT OR IGNORE INTO setting(k,v) VALUES(?,?)", (k, v))

        # One-time reset: remove legacy candidates and their old vote records,
        # then seed the four campus representatives requested by the owner.
        seeded = c.execute("SELECT v FROM setting WHERE k='campus_seed_v2'").fetchone()
        if not seeded:
            c.execute("DELETE FROM ballot")
            c.execute("DELETE FROM candidate")
            for item in CANDIDATES:
                c.execute(
                    """INSERT INTO candidate(no,name,photo,vision,university,solution)
                       VALUES(?,?,?,?,?,?)""",
                    (item["no"], item["name"], item["photo"], item["vision"],
                     item["university"], item["solution"]),
                )
            c.execute("INSERT INTO setting(k,v) VALUES('campus_seed_v2','1')")
        else:
            # Keep seeded candidates in sync if the app is first deployed on a clean DB.
            count = c.execute("SELECT COUNT(*) FROM candidate").fetchone()[0]
            if count == 0:
                for item in CANDIDATES:
                    c.execute(
                        """INSERT INTO candidate(no,name,photo,vision,university,solution)
                           VALUES(?,?,?,?,?,?)""",
                        (item["no"], item["name"], item["photo"], item["vision"],
                         item["university"], item["solution"]),
                    )
        if c.execute("SELECT COUNT(*) FROM product").fetchone()[0] == 0:
            c.executemany(
                "INSERT INTO product(name,price,ballots,kind,description) VALUES(?,?,?,?,?)",
                DEFAULT_PRODUCTS,
            )


def get_settings():
    return {r["k"]: r["v"] for r in query("SELECT k,v FROM setting")}


def voting_status():
    s = get_settings()
    if s.get("open", "1") != "1":
        return "Ditutup"
    now = datetime.now()
    if now < datetime.fromisoformat(s["start"]):
        return "Belum dibuka"
    if now > datetime.fromisoformat(s["end"]):
        return "Sudah berakhir"
    return "Berlangsung"


def money(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")


def remaining_votes(email):
    return query("SELECT COUNT(*) AS n FROM ballot WHERE user=? AND used=0", (email,))[0]["n"]


def create_transaction(email, product_id, qty):
    p = query("SELECT * FROM product WHERE id=?", (product_id,))
    if not p:
        return None
    p = p[0]
    trx_id = "VC-" + datetime.now().strftime("%y%m%d%H%M%S%f")
    execute(
        "INSERT INTO trx VALUES(?,?,?,?,?,?,?,?,NULL)",
        (trx_id, email, p["id"], p["name"], qty, p["price"] * qty,
         "pending", datetime.now().isoformat(timespec="seconds")),
    )
    return trx_id


def confirm_demo_payment(trx_id, email):
    """Demo only. In production, call this only from a verified payment webhook."""
    with get_conn() as c:
        c.execute("BEGIN IMMEDIATE")
        trx = c.execute(
            "SELECT * FROM trx WHERE id=? AND user=?", (trx_id, email)
        ).fetchone()
        if not trx or trx["status"] != "pending":
            c.rollback()
            return 0
        product = c.execute(
            "SELECT ballots FROM product WHERE id=?", (trx["product_id"],)
        ).fetchone()
        vote_count = int(product["ballots"]) * int(trx["qty"])
        c.execute(
            "UPDATE trx SET status='paid', paid_at=? WHERE id=?",
            (datetime.now().isoformat(timespec="seconds"), trx_id),
        )
        c.executemany(
            "INSERT INTO ballot(id,trx_id,user) VALUES(?,?,?)",
            [(f"{trx_id}-V{i}", trx_id, email) for i in range(1, vote_count + 1)],
        )
        c.commit()
        return vote_count


def cast_vote(email, candidate_id, amount):
    if voting_status() != "Berlangsung":
        return False, "Voting sedang tidak dibuka."
    with get_conn() as c:
        c.execute("BEGIN IMMEDIATE")
        available = c.execute(
            "SELECT id FROM ballot WHERE user=? AND used=0 ORDER BY rowid LIMIT ?",
            (email, amount),
        ).fetchall()
        if amount < 1 or len(available) < amount:
            c.rollback()
            return False, f"Hak suara tidak cukup. Sisa hak suara: {remaining_votes(email)}."
        now = datetime.now().isoformat(timespec="seconds")
        for row in available:
            c.execute(
                "UPDATE ballot SET used=1,cand_id=?,used_at=? WHERE id=? AND used=0",
                (candidate_id, now, row["id"]),
            )
        c.commit()
    return True, f"{amount} suara berhasil diberikan. Terima kasih sudah berpartisipasi!"


# ---------- Session / helpers ----------
init_db()
if "page" not in st.session_state:
    st.session_state.page = "home"
if "email" not in st.session_state:
    st.session_state.email = None


def go(page):
    st.session_state.page = page
    st.rerun()



def photo_path(filename):
    if not filename:
        return None

    filename = Path(filename)

    # Cari berdasarkan nama file, baik di folder utama maupun assets.
    candidates = [
        filename,
        APP_DIR / filename.name,
        ASSET_DIR / filename.name,
    ]

    for path in candidates:
        if path.is_file():
            return str(path)

    # Pencarian tambahan jika perbedaan huruf besar/kecil.
    for folder in [APP_DIR, ASSET_DIR]:
        if folder.exists():
            for path in folder.iterdir():
                if path.is_file() and path.name.lower() == filename.name.lower():
                    return str(path)

    return None



def candidate_data():
    return query("SELECT * FROM candidate ORDER BY no")


def header():
    left, right = st.columns([3, 2])
    with left:
        st.markdown('<div class="brand">VOTE<span>CAMPUS.</span> 🗳️</div>', unsafe_allow_html=True)
    with right:
        if st.session_state.email:
            a, b, c = st.columns([2, 1, 1])
            a.markdown(f"<div style='text-align:right;padding-top:8px;color:#7A1624;font-weight:700'>Hi, {st.session_state.email.split('@')[0]}</div>", unsafe_allow_html=True)
            if b.button("Dashboard", key="nav_dash"):
                go("dashboard")
            if c.button("Keluar", key="nav_logout"):
                st.session_state.email = None
                go("home")
        else:
            a, b = st.columns(2)
            if a.button("Beranda", key="nav_home"):
                go("home")
            if b.button("Login", type="primary", key="nav_login"):
                go("login")
    st.markdown("<hr>", unsafe_allow_html=True)


def render_candidate_card(c, idx, compact=False):
    with st.container():
        st.markdown('<div class="candidate-card">', unsafe_allow_html=True)
        img = photo_path(c["photo"] or "")
        if img:
            st.image(img, use_container_width=True)
        else:
            st.markdown(
                "<div style='height:220px;border-radius:14px;background:#f8e9eb;"
                "display:flex;align-items:center;justify-content:center;color:#B84A58;font-size:3rem'>🎓</div>",
                unsafe_allow_html=True,
            )
        st.markdown(f'<span class="candidate-no">NOMOR URUT {c["no"]}</span>', unsafe_allow_html=True)
        st.markdown(f'<div class="candidate-name">{c["name"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="candidate-campus">{c["university"]}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        if not compact:
            with st.expander("Lihat visi, misi & solusi"):
                st.markdown("**Visi & misi**")
                st.write(c["vision"])
                st.markdown("**Solusi yang ditawarkan**")
                st.write(c["solution"])


def render_home():
    header()
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">Suara mahasiswa, masa depan bersama</div>
      <h1>Satu suara kecil,<br>berdampak besar.</h1>
      <p>Kenali perwakilan dari berbagai universitas, pelajari gagasan mereka,
      lalu ikut menentukan pilihanmu di Vote Campus.</p>
    </div>
    """, unsafe_allow_html=True)

    total_candidates = len(candidate_data())
    total_votes = query("SELECT COUNT(*) AS n FROM ballot WHERE used=1")[0]["n"]
    status = voting_status()
    m1, m2, m3 = st.columns(3)
    for col, label, value in [
        (m1, "Perwakilan kampus", total_candidates),
        (m2, "Suara yang sudah masuk", total_votes),
        (m3, "Status voting", status),
    ]:
        with col:
            st.markdown(
                f'<div class="metric-box"><div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="section-title">Kenali para perwakilan</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Baca visi, misi, dan solusi sebelum menentukan pilihan.</div>', unsafe_allow_html=True)
    cols = st.columns(4, gap="medium")
    for i, candidate in enumerate(candidate_data()):
        with cols[i]:
            render_candidate_card(candidate, i)

    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([3, 1])
    with left:
        st.markdown('<div class="info-box"><b>Bagaimana cara ikut voting?</b><br>Login menggunakan email, dapatkan hak suara melalui pembelian produk atau ballot, lalu gunakan hak suara untuk memilih perwakilan kampus.</div>', unsafe_allow_html=True)
    with right:
        if st.button("Login untuk voting →", type="primary", use_container_width=True):
            go("login")
    st.markdown('<div class="footer">VOTECAMPUS · Platform simulasi pemilihan perwakilan mahasiswa</div>', unsafe_allow_html=True)


def render_login():
    header()
    left, right = st.columns([1.05, 1], gap="large", vertical_alignment="center")
    with left:
        st.markdown("""
        <div class="login-wrap">
          <div class="eyebrow">Welcome, student!</div>
          <h1>Suaramu punya arti.</h1>
          <p>Masuk untuk melihat dashboard personal, membeli hak suara, dan memilih perwakilan kampus pilihanmu.</p>
          <div style="font-size:3rem;margin-top:24px">🎓 🗳️ ✨</div>
        </div>
        """, unsafe_allow_html=True)
        student = photo_path("student.jpg")
        if student:
            st.image(student, use_container_width=True)
        else:
            st.warning("Foto student.jpg tidak ditemukan.")
        with right:
            st.markdown('<div class="section-title">Login pemilih</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-sub">Gunakan email aktif untuk masuk ke halaman voting.</div>', unsafe_allow_html=True)
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="nama@email.com")
            submitted = st.form_submit_button("Masuk ke dashboard", type="primary", use_container_width=True)
            if submitted:
                email = email.strip().lower()
                if "@" not in email or "." not in email.split("@")[-1]:
                    st.error("Masukkan alamat email yang valid.")
                else:
                    st.session_state.email = email
                    go("dashboard")
        st.caption("Catatan: login pada versi ini menggunakan email sebagai identitas demo, belum memakai verifikasi OTP/password.")
        if st.button("← Kembali ke beranda"):
            go("home")


def render_dashboard():
    header()
    email = st.session_state.email
    if not email:
        go("login")
    available = remaining_votes(email)
    used = query("SELECT COUNT(*) AS n FROM ballot WHERE user=? AND used=1", (email,))[0]["n"]
    purchases = query("SELECT COUNT(*) AS n FROM trx WHERE user=? AND status='paid'", (email,))[0]["n"]

    st.markdown(f"""
    <div class="hero">
      <div class="eyebrow">Personal dashboard</div>
      <h1>Halo, {email.split('@')[0]} 👋</h1>
      <p>Selamat datang kembali. Yuk, cek hak suara dan lanjutkan partisipasimu di Vote Campus.</p>
    </div>
    """, unsafe_allow_html=True)
    a, b, c = st.columns(3)
    for col, label, val in [
        (a, "Hak suara tersedia", available),
        (b, "Suara digunakan", used),
        (c, "Pembelian berhasil", purchases),
    ]:
        with col:
            st.markdown(f'<div class="metric-box"><div class="metric-label">{label}</div><div class="metric-value">{val}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Lanjutkan aktivitasmu</div>', unsafe_allow_html=True)
    x1, x2 = st.columns(2, gap="large")
    with x1:
        st.markdown('<div class="info-box"><h3 style="color:#7A1624">🛍️ Dapatkan hak suara</h3><p>Beli paket ballot atau produk yang menyediakan bonus hak suara. Hak suara masuk setelah pembayaran dikonfirmasi.</p></div>', unsafe_allow_html=True)
        if st.button("Lihat produk & ballot", type="primary", use_container_width=True):
            go("shop")
    with x2:
        st.markdown('<div class="info-box"><h3 style="color:#7A1624">🗳️ Berikan suaramu</h3><p>Pilih perwakilan kampus yang menurutmu membawa gagasan paling relevan.</p></div>', unsafe_allow_html=True)
        if st.button("Mulai voting", type="primary", use_container_width=True):
            go("vote")
    st.markdown('<div class="section-title">Daftar perwakilan</div>', unsafe_allow_html=True)
    cols = st.columns(4, gap="medium")
    for i, candidate in enumerate(candidate_data()):
        with cols[i]:
            render_candidate_card(candidate, i, compact=True)
    st.markdown('<div class="footer">Pastikan kamu membaca visi, misi, dan solusi sebelum memilih.</div>', unsafe_allow_html=True)


def render_shop():
    header()
    if not st.session_state.email:
        go("login")
    email = st.session_state.email
    st.markdown('<div class="section-title">Pilih paket hak suara</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Setiap pembelian yang berhasil akan menghasilkan hak suara sesuai paket.</div>', unsafe_allow_html=True)
    st.info("Mode demo: pembayaran dapat disimulasikan di bawah. Untuk transaksi sungguhan, hubungkan payment gateway dan webhook terverifikasi.")
    products = query("SELECT * FROM product ORDER BY price")
    cols = st.columns(2, gap="large")
    for i, p in enumerate(products):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"### {p['name']}")
                st.markdown(f"<div style='font-size:1.8rem;font-weight:800;color:#7A1624'>{money(p['price'])}</div>", unsafe_allow_html=True)
                st.write(p.get("description") or f"{p['ballots']} hak suara per item")
                st.caption(f"{p['ballots']} hak suara · {p['kind'].capitalize()}")
                qty = st.number_input("Jumlah paket", min_value=1, max_value=20, value=1, key=f"qty_{p['id']}")
                if st.button("Buat pesanan", key=f"order_{p['id']}", use_container_width=True):
                    st.session_state.pending_trx = create_transaction(email, p["id"], int(qty))
                    go("shop")
    pending = st.session_state.get("pending_trx")
    if pending:
        trx = query("SELECT * FROM trx WHERE id=? AND user=?", (pending, email))
        if trx and trx[0]["status"] == "pending":
            t = trx[0]
            st.markdown("---")
            st.markdown("### Ringkasan pesanan")
            st.write(f"**{t['item']} × {t['qty']}**")
            st.write(f"Total pembayaran: **{money(t['amount'])}**")
            p = query("SELECT ballots FROM product WHERE id=?", (t["product_id"],))[0]
            st.write(f"Hak suara yang akan diterima: **{p['ballots'] * t['qty']}**")
            if st.button("Simulasikan pembayaran berhasil", type="primary"):
                count = confirm_demo_payment(pending, email)
                st.session_state.pop("pending_trx", None)
                st.success(f"Pembayaran demo berhasil. {count} hak suara ditambahkan ke akunmu.")
                st.rerun()
    if st.button("← Kembali ke dashboard"):
        go("dashboard")


def render_vote():
    header()
    if not st.session_state.email:
        go("login")
    email = st.session_state.email
    available = remaining_votes(email)
    st.markdown('<div class="section-title">Saatnya menentukan pilihan</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Satu hak suara yang digunakan dihitung sebagai satu suara untuk kandidat pilihanmu.</div>', unsafe_allow_html=True)
    st.metric("Hak suara tersedia", available)
    status = voting_status()
    if status != "Berlangsung":
        st.warning(f"Voting {status.lower()}.")
    elif available == 0:
        st.info("Kamu belum memiliki hak suara. Buka menu produk & ballot untuk mendapatkannya.")
    candidates = candidate_data()
    cols = st.columns(2, gap="large")
    for i, c in enumerate(candidates):
        with cols[i % 2]:
            with st.container(border=True):
                img = photo_path(c["photo"] or "")
                if img:
                    st.image(img, use_container_width=True)
                st.markdown(f"**{c['no']}. {c['name']}**")
                st.caption(c["university"])
                with st.expander("Baca visi dan solusi"):
                    st.markdown("**Visi & misi**")
                    st.write(c["vision"])
                    st.markdown("**Solusi**")
                    st.write(c["solution"])
                amount = st.number_input(
                    "Jumlah suara untuk kandidat ini", min_value=1,
                    max_value=max(available, 1), value=1, key=f"vote_amount_{c['id']}"
                )
                if st.button(
                    f"Pilih {c['name'].split()[0]}",
                    key=f"cast_{c['id']}", type="primary",
                    disabled=(available == 0 or status != "Berlangsung"),
                    use_container_width=True,
                ):
                    ok, message = cast_vote(email, c["id"], int(amount))
                    (st.success if ok else st.error)(message)
                    if ok:
                        st.rerun()
    if st.button("← Kembali ke dashboard"):
        go("dashboard")


def render_history():
    header()
    if not st.session_state.email:
        go("login")
    email = st.session_state.email
    st.markdown('<div class="section-title">Aktivitas akun</div>', unsafe_allow_html=True)
    st.markdown("**Riwayat pembelian**")
    purchases = pd.DataFrame(query(
        "SELECT id AS transaksi,item AS produk,qty AS jumlah,amount AS total,status,created_at AS waktu "
        "FROM trx WHERE user=? ORDER BY created_at DESC", (email,)
    ))
    st.dataframe(purchases, use_container_width=True, hide_index=True)
    st.markdown("**Riwayat voting**")
    votes = pd.DataFrame(query(
        """SELECT c.no AS nomor,c.name AS kandidat,c.university AS universitas,b.used_at AS waktu
           FROM ballot b JOIN candidate c ON c.id=b.cand_id
           WHERE b.user=? AND b.used=1 ORDER BY b.used_at DESC""", (email,)
    ))
    st.dataframe(votes, use_container_width=True, hide_index=True)
    if st.button("← Kembali ke dashboard"):
        go("dashboard")


def render_results():
    header()
    st.markdown('<div class="section-title">Rekapitulasi suara</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Hasil dihitung dari hak suara yang sudah digunakan.</div>', unsafe_allow_html=True)
    df = pd.DataFrame(query(
        """SELECT c.no AS nomor,c.name AS kandidat,c.university AS universitas,
           COUNT(b.id) AS suara FROM candidate c
           LEFT JOIN ballot b ON b.cand_id=c.id AND b.used=1
           GROUP BY c.id ORDER BY suara DESC,c.no"""
    ))
    total = int(df["suara"].sum()) if not df.empty else 0
    st.metric("Total suara masuk", total)
    if total:
        df["persentase"] = (df["suara"] / total * 100).round(1)
        st.bar_chart(df.set_index("kandidat")["suara"])
    st.dataframe(df, use_container_width=True, hide_index=True)
    if st.button("← Kembali ke dashboard"):
        go("dashboard")


def render_admin():
    header()
    st.markdown('<div class="section-title">Panel admin</div>', unsafe_allow_html=True)
    try:
        pin_default = str(st.secrets["ADMIN_PIN"])
    except Exception:
        pin_default = os.environ.get("ADMIN_PIN", "1234")
    if not st.session_state.get("admin_ok"):
        pin = st.text_input("PIN admin", type="password")
        if st.button("Login admin", type="primary"):
            if pin == pin_default:
                st.session_state.admin_ok = True
                st.rerun()
            st.error("PIN admin salah.")
        st.caption("Ubah ADMIN_PIN di pengaturan hosting sebelum aplikasi dipublikasikan.")
        return
    tabs = st.tabs(["Periode voting", "Kandidat", "Produk", "Data & ekspor"])
    with tabs[0]:
        s = get_settings()
        title = st.text_input("Judul event", s["title"])
        start = datetime.fromisoformat(s["start"])
        end = datetime.fromisoformat(s["end"])
        d1 = st.date_input("Tanggal mulai", start.date())
        d2 = st.date_input("Tanggal selesai", end.date())
        opened = st.checkbox("Voting diaktifkan", s.get("open") == "1")
        if st.button("Simpan pengaturan periode", type="primary"):
            values = {
                "title": title,
                "start": datetime.combine(d1, time(0, 0)).isoformat(timespec="minutes"),
                "end": datetime.combine(d2, time(23, 59)).isoformat(timespec="minutes"),
                "open": "1" if opened else "0",
            }
            for k, v in values.items():
                execute("UPDATE setting SET v=? WHERE k=?", (v, k))
            st.success("Pengaturan tersimpan.")
            st.rerun()
    with tabs[1]:
        st.caption("Data awal berisi empat perwakilan kampus. Foto dibaca dari folder assets.")
        for c in candidate_data():
            with st.expander(f"{c['no']}. {c['name']} — {c['university']}"):
                new_vision = st.text_area("Visi & misi", c["vision"], key=f"vision_{c['id']}")
                new_solution = st.text_area("Solusi", c["solution"], key=f"solution_{c['id']}")
                if st.button("Simpan perubahan", key=f"save_c_{c['id']}"):
                    execute("UPDATE candidate SET vision=?,solution=? WHERE id=?",
                            (new_vision, new_solution, c["id"]))
                    st.success("Profil kandidat diperbarui.")
                    st.rerun()
    with tabs[2]:
        products = query("SELECT * FROM product ORDER BY id")
        for p in products:
            st.write(f"**{p['name']}** · {money(p['price'])} · {p['ballots']} suara")
        with st.form("new_product", clear_on_submit=True):
            name = st.text_input("Nama produk/paket")
            price = st.number_input("Harga (Rp)", min_value=0, step=1000)
            votes = st.number_input("Hak suara per item", min_value=1, max_value=100, value=1)
            kind = st.selectbox("Jenis", ["ballot", "produk"])
            desc = st.text_input("Deskripsi")
            if st.form_submit_button("Tambah produk") and name.strip():
                execute("INSERT INTO product(name,price,ballots,kind,description) VALUES(?,?,?,?,?)",
                        (name.strip(), int(price), int(votes), kind, desc.strip()))
                st.success("Produk ditambahkan.")
                st.rerun()
    with tabs[3]:
        users = pd.DataFrame(query(
            """SELECT user AS pemilih,COUNT(*) AS total_hak_suara,
               SUM(used) AS suara_digunakan,COUNT(*)-SUM(used) AS sisa
               FROM ballot GROUP BY user"""
        ))
        st.markdown("**Rekap pemilih**")
        st.dataframe(users, use_container_width=True, hide_index=True)
        transactions = pd.DataFrame(query("SELECT * FROM trx ORDER BY created_at DESC"))
        st.markdown("**Transaksi**")
        st.dataframe(transactions, use_container_width=True, hide_index=True)
        if not users.empty and st.download_button("Unduh rekap pemilih CSV", users.to_csv(index=False), "rekap-pemilih.csv", "text/csv"):
            pass
        results = pd.DataFrame(query(
            """SELECT c.no,c.name,c.university,COUNT(b.id) suara
               FROM candidate c LEFT JOIN ballot b ON b.cand_id=c.id AND b.used=1
               GROUP BY c.id ORDER BY c.no"""
        ))
        st.download_button("Unduh hasil voting CSV", results.to_csv(index=False), "hasil-voting.csv", "text/csv")
    if st.button("Keluar dari admin"):
        st.session_state.admin_ok = False
        st.rerun()


# ---------- Main navigation ----------
if st.session_state.page == "home":
    render_home()
elif st.session_state.page == "login":
    render_login()
elif st.session_state.page == "dashboard":
    render_dashboard()
elif st.session_state.page == "shop":
    render_shop()
elif st.session_state.page == "vote":
    render_vote()
elif st.session_state.page == "history":
    render_history()
elif st.session_state.page == "results":
    render_results()
elif st.session_state.page == "admin":
    render_admin()

# Compact footer navigation, intentionally after the main content.
if st.session_state.email and st.session_state.page != "login":
    st.markdown("<hr>", unsafe_allow_html=True)
    nav = st.columns(5)
    options = [
        ("Dashboard", "dashboard"), ("Beli hak suara", "shop"),
        ("Voting", "vote"), ("Riwayat", "history"), ("Hasil", "results")
    ]
    for col, (label, page) in zip(nav, options):
        with col:
            if st.button(label, key=f"bottom_{page}", use_container_width=True):
                go(page)
elif st.session_state.page == "home":
    if st.button("Admin", key="admin_entry"):
        go("admin")
