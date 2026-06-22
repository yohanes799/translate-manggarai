# parser_ast.py

def proses_parser(tokens):
    """
    Parser fleksibel yang membentuk AST berdasarkan tipe kalimat.
    Digunakan untuk kedua arah terjemahan.
    """
    if not tokens:
        return None

    is_interogatif = any(t[0] in ('PARTIKEL_TANYA', 'TAM_TANYA') for t in tokens)

    if is_interogatif:
        return {
            'node_type': 'POHON_KALIMAT_TANYA',
            'daftar_token': tokens
        }

    return {
        'node_type': 'POHON_KALIMAT_BERITA',
        'daftar_token': tokens
    }
