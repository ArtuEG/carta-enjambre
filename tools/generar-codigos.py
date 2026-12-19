#!/usr/bin/env python3
"""Genera el mapa hash -> nombre para index.html a partir de keys/keys.xlsx.

Uso:
    python3 tools/generar-codigos.py

Copia la salida dentro de ACCESS.codes en index.html. Los códigos nunca se
imprimen ni se guardan en el repo: solo su hash SHA-256.
"""
import hashlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

SALT = 'enjambre-nochebuena-2026'
XLSX = 'keys/keys.xlsx'
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def read_rows(path):
    z = zipfile.ZipFile(path)
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall(f'{NS}si'):
            shared.append(''.join(t.text or '' for t in si.iter(f'{NS}t')))
    sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    rows = []
    for row in sheet.iter(f'{NS}row'):
        cells = {}
        for c in row.findall(f'{NS}c'):
            col = re.match(r'[A-Z]+', c.get('r')).group(0)
            v = c.find(f'{NS}v')
            if v is None:
                continue
            cells[col] = shared[int(v.text)] if c.get('t') == 's' else v.text
        rows.append(cells)
    return rows


def main():
    try:
        rows = read_rows(XLSX)
    except FileNotFoundError:
        sys.exit(f'No encuentro {XLSX}')

    header = next((r for r in rows if 'Nombre' in r.values()), None)
    if header is None:
        sys.exit('No encuentro la fila de encabezados (Nombre / Código).')

    name_col = next(c for c, v in header.items() if v == 'Nombre')
    code_col = next(c for c, v in header.items() if str(v).startswith('Código'))

    entries = []
    for cells in rows[rows.index(header) + 1:]:
        name = (cells.get(name_col) or '').strip()
        raw = cells.get(code_col)
        if not name or raw is None:
            continue
        code = str(int(float(raw))).zfill(8)
        if not re.fullmatch(r'\d{8}', code):
            sys.exit(f'Código inválido para {name}')
        entries.append((name, hashlib.sha256((SALT + code).encode()).hexdigest()))

    print(f'{len(entries)} entradas')
    for name, h in entries:
        print(f"          '{h}': '{name}',")


if __name__ == '__main__':
    main()
