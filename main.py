# main.py
import sys
from lexer import proses_lexer, proses_lexer_reverse
from parser_ast import proses_parser


def translate_tree_traversal(ast):
    """
    Mentransformasikan AST menjadi string kalimat utuh.
    Berlaku untuk kedua arah terjemahan.
    """
    if not ast:
        return ""

    tokens = ast['daftar_token']

    # Kata tunggal
    if len(tokens) == 1:
        return tokens[0][2].capitalize()

    # Kalimat Berita
    if ast['node_type'] == 'POHON_KALIMAT_BERITA':
        hasil_kata = [token[2] for token in tokens]
        return " ".join(hasil_kata).capitalize()

    # Kalimat Tanya — partikel tanya selalu di belakang
    elif ast['node_type'] == 'POHON_KALIMAT_TANYA':
        kata_tubuh = []
        partikel_akhir = ""

        for kategori, kata_asal, arti_kata in tokens:
            if kategori in ('PARTIKEL_TANYA', 'TAM_TANYA'):
                partikel_akhir = arti_kata
            else:
                kata_tubuh.append(arti_kata)

        kalimat_tanya = " ".join(kata_tubuh)
        if partikel_akhir:
            kalimat_tanya = f"{kalimat_tanya} {partikel_akhir}"

        return kalimat_tanya.capitalize() + "?"

    return ""


def jalankan_translator():
    print("======================================================================")
    print("   MANGGARAI TRANSLATOR WITH FLEXIBLE PARSER (100% KAMUS JSON)")
    print("   Arah: [1] Indonesia→Manggarai  [2] Manggarai→Indonesia")
    print("   (Ketik 'keluar' atau 'exit' untuk berhenti)")
    print("======================================================================")

    while True:
        arah = input("\nPilih arah terjemahan (1/2): ").strip()
        if arah in ['keluar', 'exit']:
            print("\nProgram sukses dihentikan. Terima kasih!")
            sys.exit()

        user_input = input("Masukan kata atau kalimat: ").strip()

        if user_input.lower() in ['keluar', 'exit']:
            print("\nProgram sukses dihentikan. Terima kasih!")
            sys.exit()

        if not user_input:
            continue

        try:
            if arah == '2':
                daftar_token = proses_lexer_reverse(user_input)
            else:
                daftar_token = proses_lexer(user_input)

            pohon_ast = proses_parser(daftar_token)
            hasil = translate_tree_traversal(pohon_ast)
            print(f"Hasil Terjemahan: {hasil}")

        except SyntaxError as e:
            print(f"Gagal Menerjemahkan -> {e}")

        print("-" * 70)


if __name__ == '__main__':
    jalankan_translator()
