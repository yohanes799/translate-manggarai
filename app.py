# app.py - Flask web server untuk Manggarai Translator
from flask import Flask, render_template, request, jsonify
from lexer import proses_lexer, proses_lexer_reverse
from parser_ast import proses_parser
from main import translate_tree_traversal
import json
import os

app = Flask(__name__)

def muat_kamus():
    """Memuat kamus untuk keperluan fitur browse kamus"""
    base_dir = os.path.dirname(__file__)
    jalur_file = os.path.join(base_dir, 'kamus_indonesia_manggarai.json')
    if os.path.exists(jalur_file):
        with open(jalur_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/translate', methods=['POST'])
def translate():
    """Indonesia → Manggarai"""
    data = request.get_json()
    kalimat = data.get('kalimat', '').strip()

    if not kalimat:
        return jsonify({'success': False, 'error': 'Input tidak boleh kosong.'})

    try:
        daftar_token = proses_lexer(kalimat)
        pohon_ast    = proses_parser(daftar_token)
        hasil        = translate_tree_traversal(pohon_ast)

        token_info = [
            {'kategori': t[0], 'kata_asal': t[1], 'arti': t[2]}
            for t in daftar_token
        ]

        return jsonify({
            'success': True,
            'input': kalimat,
            'hasil': hasil,
            'tipe_kalimat': pohon_ast['node_type'],
            'tokens': token_info
        })

    except SyntaxError as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/translate-reverse', methods=['POST'])
def translate_reverse():
    """Manggarai → Indonesia"""
    data = request.get_json()
    kalimat = data.get('kalimat', '').strip()

    if not kalimat:
        return jsonify({'success': False, 'error': 'Input tidak boleh kosong.'})

    try:
        daftar_token = proses_lexer_reverse(kalimat)
        pohon_ast    = proses_parser(daftar_token)
        hasil        = translate_tree_traversal(pohon_ast)

        token_info = [
            {'kategori': t[0], 'kata_asal': t[1], 'arti': t[2]}
            for t in daftar_token
        ]

        return jsonify({
            'success': True,
            'input': kalimat,
            'hasil': hasil,
            'tipe_kalimat': pohon_ast['node_type'],
            'tokens': token_info
        })

    except SyntaxError as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/kamus', methods=['GET'])
def kamus():
    """Endpoint untuk browse kamus dengan pagination dan pencarian"""
    kamus_data = muat_kamus()
    q        = request.args.get('q', '').lower().strip()
    page     = int(request.args.get('page', 1))
    per_page = 20

    if q:
        filtered = [
            item for item in kamus_data
            if q in item.get('headword', '').lower()
            or q in item.get('manggarai_text', '').lower()
        ]
    else:
        filtered = kamus_data

    total = len(filtered)
    start = (page - 1) * per_page
    end   = start + per_page
    items = filtered[start:end]

    return jsonify({
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page,
        'items': items
    })


@app.route('/api/stats', methods=['GET'])
def stats():
    kamus_data = muat_kamus()
    return jsonify({'total_kata': len(kamus_data)})


if __name__ == '__main__':
    print("======================================================================")
    print("   MANGGARAI TRANSLATOR - Web UI")
    print("   Buka browser dan akses: http://localhost:5000")
    print("======================================================================")
    app.run(debug=True, port=5000)
