#!/usr/bin/env node
/**
 * Valida www/data/crosswords-bank.json e garante sincronização com os HTMLs.
 * Uso:
 *   node scripts/validate-bank.js
 *   node scripts/validate-bank.js --sync
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const BANK_PATH = path.join(ROOT, 'www', 'data', 'crosswords-bank.json');
const HTML_TARGETS = [
  path.join(ROOT, 'www', 'index.html'),
  path.join(ROOT, 'jogos_da_kuromi_edi_o_luisa.html')
];
const START_MARKER = '/* CW_BANK_START */';
const END_MARKER = '/* CW_BANK_END */';
const SHOULD_SYNC = process.argv.includes('--sync');

function fail(msg) {
  console.error(`ERRO: ${msg}`);
  process.exitCode = 1;
}

function validateWordEntry(entry, ctx) {
  if (!entry || typeof entry !== 'object') {
    fail(`${ctx}: entrada inválida.`);
    return false;
  }
  if (typeof entry.word !== 'string' || !/^[A-Z]{3,11}$/.test(entry.word)) {
    fail(`${ctx}: palavra "${entry.word}" deve ter 3 a 11 letras maiúsculas A-Z (sem acento/espaço).`);
    return false;
  }
  if (typeof entry.clue !== 'string' || entry.clue.trim().length < 10) {
    fail(`${ctx} (${entry.word}): dica muito curta ou ausente.`);
    return false;
  }
  if (typeof entry.note !== 'string' || entry.note.trim().length < 10) {
    fail(`${ctx} (${entry.word}): nota de estudo muito curta ou ausente.`);
    return false;
  }
  if (entry.altClues !== undefined) {
    if (!Array.isArray(entry.altClues) || entry.altClues.some(c => typeof c !== 'string' || c.trim().length < 10)) {
      fail(`${ctx} (${entry.word}): altClues deve ser um array de dicas com pelo menos 10 caracteres.`);
      return false;
    }
  }
  return true;
}

function validatePackGrid(pack, validCategories) {
  const ctx = `pack "${pack.id}"`;
  if (!pack.id || !pack.name || !Array.isArray(pack.entries) || pack.entries.length < 4) {
    fail(`${ctx}: campos obrigatórios ausentes ou menos de 4 palavras.`);
    return;
  }
  if (!validCategories.has(pack.categoryId)) {
    fail(`${ctx}: categoryId "${pack.categoryId}" não existe em categories.`);
  }
  if (!Number.isInteger(pack.rows) || !Number.isInteger(pack.cols) || pack.rows < 5 || pack.cols < 5 || pack.rows > 12 || pack.cols > 12) {
    fail(`${ctx}: dimensões inválidas (${pack.rows}x${pack.cols}).`);
    return;
  }

  const grid = new Map();
  const cellOwners = new Map();
  const seenWords = new Set();
  const seenStarts = new Set();

  for (let i = 0; i < pack.entries.length; i++) {
    const e = pack.entries[i];
    if (!validateWordEntry(e, `${ctx} entry[${i}]`)) continue;
    if (e.dir !== 'H' && e.dir !== 'V') {
      fail(`${ctx} (${e.word}): direção inválida "${e.dir}".`);
      continue;
    }
    if (seenWords.has(e.word)) {
      fail(`${ctx}: palavra duplicada "${e.word}".`);
    }
    seenWords.add(e.word);

    const startKey = `${e.dir}:${e.r}:${e.c}`;
    if (seenStarts.has(startKey)) {
      fail(`${ctx}: início duplicado em ${startKey}.`);
    }
    seenStarts.add(startKey);

    // Check cell before start and after end
    const dr = e.dir === 'V' ? 1 : 0;
    const dc = e.dir === 'H' ? 1 : 0;
    const beforeKey = `${e.r - dr},${e.c - dc}`;
    const afterKey = `${e.r + dr * e.word.length},${e.c + dc * e.word.length}`;
    if (grid.has(beforeKey)) {
      fail(`${ctx} (${e.word}): encosta imediatamente antes do início em ${beforeKey}.`);
    }
    if (grid.has(afterKey)) {
      fail(`${ctx} (${e.word}): encosta imediatamente após o fim em ${afterKey}.`);
    }

    for (let k = 0; k < e.word.length; k++) {
      const r = e.r + dr * k;
      const c = e.c + dc * k;
      if (r < 0 || c < 0 || r >= pack.rows || c >= pack.cols) {
        fail(`${ctx} (${e.word}): fora dos limites em (${r},${c}).`);
        continue;
      }
      const key = `${r},${c}`;
      const existing = grid.get(key);
      if (existing && existing !== e.word[k]) {
        fail(`${ctx} (${e.word}): colisão em (${r},${c}) "${existing}" != "${e.word[k]}".`);
      }
      if (!existing) {
        grid.set(key, e.word[k]);
        cellOwners.set(key, [i]);
      } else {
        cellOwners.get(key).push(i);
      }
    }
  }

  // Verify no unintended perpendicular touching without intersection
  for (let i = 0; i < pack.entries.length; i++) {
    const e = pack.entries[i];
    if (!e || (e.dir !== 'H' && e.dir !== 'V')) continue;
    const dr = e.dir === 'V' ? 1 : 0;
    const dc = e.dir === 'H' ? 1 : 0;
    const pr = e.dir === 'H' ? 1 : 0;
    const pc = e.dir === 'V' ? 1 : 0;
    for (let k = 0; k < e.word.length; k++) {
      const r = e.r + dr * k;
      const c = e.c + dc * k;
      const owners = cellOwners.get(`${r},${c}`) || [];
      if (owners.length > 1) continue; // valid crossing
      for (const s of [-1, 1]) {
        const nk = `${r + pr * s},${c + pc * s}`;
        if (grid.has(nk)) {
          fail(`${ctx} (${e.word}): toque lateral paralelo não-cruzado em (${r},${c}) vizinho de (${r + pr * s},${c + pc * s}).`);
        }
      }
    }
  }

  // Verify single connected component
  const adj = Array.from({ length: pack.entries.length }, () => new Set());
  for (const owners of cellOwners.values()) {
    for (let a = 0; a < owners.length; a++) {
      for (let b = a + 1; b < owners.length; b++) {
        adj[owners[a]].add(owners[b]);
        adj[owners[b]].add(owners[a]);
      }
    }
  }
  const visited = new Set([0]);
  const queue = [0];
  while (queue.length) {
    const cur = queue.shift();
    for (const nxt of adj[cur]) {
      if (!visited.has(nxt)) {
        visited.add(nxt);
        queue.push(nxt);
      }
    }
  }
  if (visited.size !== pack.entries.length) {
    fail(`${ctx}: grade desconectada (${visited.size}/${pack.entries.length} palavras conectadas).`);
  }
}

function main() {
  if (!fs.existsSync(BANK_PATH)) {
    console.error(`Banco não encontrado: ${BANK_PATH}`);
    process.exit(1);
  }
  const raw = fs.readFileSync(BANK_PATH, 'utf8');
  const bank = JSON.parse(raw);

  if (bank.schemaVersion !== 1) fail('schemaVersion deve ser 1.');
  if (typeof bank.bankVersion !== 'string' || !bank.bankVersion.trim()) fail('bankVersion ausente.');
  if (!Array.isArray(bank.categories) || bank.categories.length < 4) fail('categories deve ter ao menos 4 itens.');
  if (!Array.isArray(bank.packs) || bank.packs.length < 4) fail('packs deve ter ao menos 4 cruzadas.');
  if (!Array.isArray(bank.words) || bank.words.length < 40) fail('words deve ter ao menos 40 conceitos.');

  const validCats = new Set();
  for (const cat of bank.categories || []) {
    if (!cat.id || !cat.name) fail(`categoria inválida: ${JSON.stringify(cat)}`);
    if (validCats.has(cat.id)) fail(`categoria duplicada: ${cat.id}`);
    validCats.add(cat.id);
  }

  const seenPackIds = new Set();
  for (const pack of bank.packs || []) {
    if (seenPackIds.has(pack.id)) fail(`pack id duplicado: ${pack.id}`);
    seenPackIds.add(pack.id);
    validatePackGrid(pack, validCats);
  }

  const seenWordIds = new Set();
  const seenGlobalWords = new Set();
  const catCounts = {};
  for (let i = 0; i < (bank.words || []).length; i++) {
    const w = bank.words[i];
    if (!validateWordEntry(w, `words[${i}]`)) continue;
    if (!w.id) fail(`words[${i}] (${w.word}): id ausente.`);
    if (seenWordIds.has(w.id)) fail(`word id duplicado: ${w.id}`);
    seenWordIds.add(w.id);
    if (seenGlobalWords.has(w.word)) fail(`palavra duplicada no banco words[]: ${w.word}`);
    seenGlobalWords.add(w.word);
    if (!validCats.has(w.categoryId) || w.categoryId === 'misto') {
      fail(`words[${i}] (${w.word}): categoryId inválido "${w.categoryId}".`);
    }
    catCounts[w.categoryId] = (catCounts[w.categoryId] || 0) + 1;
  }

  if (process.exitCode) {
    process.exit(process.exitCode);
  }

  const embeddedSnippet = `${START_MARKER}\n    const DEFAULT_CW_BANK = ${JSON.stringify(bank)};\n    ${END_MARKER}`;

  for (const htmlPath of HTML_TARGETS) {
    if (!fs.existsSync(htmlPath)) continue;
    const html = fs.readFileSync(htmlPath, 'utf8');
    const sIdx = html.indexOf(START_MARKER);
    const eIdx = html.indexOf(END_MARKER);
    if (sIdx === -1 || eIdx === -1 || eIdx < sIdx) {
      fail(`${path.basename(htmlPath)}: marcadores CW_BANK_START/CW_BANK_END não encontrados.`);
      continue;
    }
    const existing = html.slice(sIdx, eIdx + END_MARKER.length);
    if (SHOULD_SYNC) {
      if (existing !== embeddedSnippet) {
        const updated = html.slice(0, sIdx) + embeddedSnippet + html.slice(eIdx + END_MARKER.length);
        fs.writeFileSync(htmlPath, updated, 'utf8');
        console.log(`Sincronizado: ${path.basename(htmlPath)}`);
      } else {
        console.log(`Já sincronizado: ${path.basename(htmlPath)}`);
      }
    } else if (existing !== embeddedSnippet) {
      fail(`${path.basename(htmlPath)} está fora de sincronia com www/data/crosswords-bank.json (rode com --sync).`);
    }
  }

  if (!process.exitCode) {
    console.log(
      `OK! Banco v${bank.bankVersion} válido: ${bank.packs.length} cruzadas prontas, ${bank.words.length} conceitos ` +
      `(${Object.entries(catCounts).map(([k, v]) => `${k}: ${v}`).join(', ')}).`
    );
  }
}

main();
