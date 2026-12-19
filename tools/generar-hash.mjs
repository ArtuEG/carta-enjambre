#!/usr/bin/env node
// Genera el hash SHA-256 (salt + código) que usa index.html para validar el acceso.
//
// Uso:
//   node tools/generar-hash.mjs 12345678
//
// Copia el hash resultante en AUTH.hash dentro de index.html.
import { createHash } from 'node:crypto';

// Debe coincidir con AUTH.salt en index.html (el salt es público, no secreto).
const SALT = 'enjambre-nochebuena-2026';

const code = process.argv[2];

if (!/^\d{8}$/.test(code ?? '')) {
  console.error('Uso: node tools/generar-hash.mjs <código de 8 dígitos>');
  process.exit(1);
}

console.log(createHash('sha256').update(SALT + code).digest('hex'));
