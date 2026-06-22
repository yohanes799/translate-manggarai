# lexer.py
import json
import os

def muat_kamus_json():
    """Memuat file kamus_indonesia_manggarai.json dari folder proyek"""
    base_dir = os.path.dirname(__file__)
    jalur_file = os.path.join(base_dir, 'kamus_indonesia_manggarai.json')
    if os.path.exists(jalur_file):
        with open(jalur_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

# ─────────────────────────────────────────────
#  INDONESIA → MANGGARAI
# ─────────────────────────────────────────────

def cari_kata_di_kamus(kata_target, data_kamus):
    """Mencari arti Manggarai dari kata Indonesia"""
    if not data_kamus or not isinstance(data_kamus, list):
        return None

    for item in data_kamus:
        if item.get('headword', '').lower().strip() == kata_target.lower().strip():
            raw_text = item.get('manggarai_text', '')
            terjemahan = raw_text.replace(';', '').split(',')[0].strip()
            return terjemahan

    # Pencadangan kosakata dasar
    pencadangan = {
        'saya': 'aku', 'aku': 'aku', 'kamu': 'hau', 'dia': 'hia',
        'sudah': 'puli', 'sudahkah': 'puli', 'makan': 'hang', 'malam': 'wie',
        'kan': 'ko', 'kah': 'gah'
    }
    return pencadangan.get(kata_target.lower().strip(), None)


def proses_lexer(kalimat_input):
    """Lexer untuk Indonesia → Manggarai"""
    input_clean = kalimat_input.strip().lower().replace("?", "").replace(".", "").replace(",", "")
    kata_kata = input_clean.split()

    if not kata_kata:
        return []

    data_kamus = muat_kamus_json()
    tokens = []

    for kata in kata_kata:
        arti = cari_kata_di_kamus(kata, data_kamus)

        if not arti:
            raise SyntaxError(f"[Lexical Error] Kata '{kata}' tidak ditemukan di kamus.")

        if kata in ['kan', 'kah']:
            kategori = 'PARTIKEL_TANYA'
        elif kata == 'sudahkah':
            kategori = 'TAM_TANYA'
        else:
            kategori = 'KATA_UMUM'

        tokens.append((kategori, kata, arti))

    return tokens


# ─────────────────────────────────────────────
#  MANGGARAI → INDONESIA  (reverse lookup)
# ─────────────────────────────────────────────

def bangun_kamus_terbalik(data_kamus):
    """
    Membangun mapping terbalik: kata Manggarai → headword Indonesia.
    Satu kata Manggarai bisa muncul di banyak entri; ambil yang pertama.
    Kata-kata dalam BLACKLIST dikecualikan karena ambigu (juga muncul sbg headword Indonesia).
    """
    # Kata-kata Manggarai yang juga menjadi headword Indonesia — harus dikecualikan
    # dari scan otomatis supaya tidak ambigu (ditangani lewat pencadangan eksplisit)
    BLACKLIST = {'aku', 'hang', 'ami', 'mori'}

    kamus_terbalik = {}
    if not data_kamus:
        return kamus_terbalik

    for item in data_kamus:
        indo = item.get('headword', '').lower().strip()
        raw  = item.get('manggarai_text', '')
        varian = [v.strip().lower() for v in raw.replace(';', ',').split(',') if v.strip()]
        for v in varian:
            if v and v not in kamus_terbalik and v not in BLACKLIST:
                kamus_terbalik[v] = indo

    return kamus_terbalik


def cari_manggarai_ke_indonesia(kata_target, data_kamus):
    """
    Mencari arti Indonesia dari kata Manggarai.
    Pencadangan eksplisit selalu diutamakan untuk kata-kata umum/ambigu.
    """
    kata = kata_target.lower().strip()

    # Pencadangan eksplisit — selalu diutamakan agar tidak tertimpa scan kamus
    pencadangan_reverse = {
        # Pronomi
        'aku': 'saya',   'ami': 'kami',  'hau': 'kamu',
        'hia': 'dia',    'isé': 'mereka',
        # TAM & aspek
        'puli': 'sudah', 'main': 'sedang', 'kole': 'lagi',
        # Verba dasar
        'hang': 'makan', 'leso': 'hari',  'wie': 'malam',
        'oles': 'tidur', 'curu': 'duduk', 'tegi': 'minta',
        # Partikel tanya
        'ko': 'kan',     'gah': 'kah',
    }

    if kata in pencadangan_reverse:
        return pencadangan_reverse[kata]

    # Fallback: scan kamus terbalik otomatis
    kamus_terbalik = bangun_kamus_terbalik(data_kamus)
    return kamus_terbalik.get(kata, None)


def proses_lexer_reverse(kalimat_input):
    """Lexer untuk Manggarai → Indonesia"""
    input_clean = kalimat_input.strip().lower().replace("?", "").replace(".", "").replace(",", "")
    kata_kata = input_clean.split()

    if not kata_kata:
        return []

    data_kamus = muat_kamus_json()
    tokens = []

    # Partikel tanya dalam bahasa Manggarai
    partikel_tanya_manggarai = {'ko', 'gah'}

    for kata in kata_kata:
        arti = cari_manggarai_ke_indonesia(kata, data_kamus)

        if not arti:
            raise SyntaxError(f"[Lexical Error] Kata Manggarai '{kata}' tidak ditemukan di kamus.")

        if kata in partikel_tanya_manggarai:
            kategori = 'PARTIKEL_TANYA'
        else:
            kategori = 'KATA_UMUM'

        tokens.append((kategori, kata, arti))

    return tokens
