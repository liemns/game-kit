// Locate embedded base64 data URIs in a single-file HTML build and name them from context.
import { createHash } from 'node:crypto';

const B64 = new Uint8Array(128);
for (const c of 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=') B64[c.charCodeAt(0)] = 1;

export const sha256 = value => createHash('sha256').update(value).digest('hex');

// Name an asset from the source text just before it, e.g. `"r004/food/tuna":new URL("data:`
// or `id:"soccer.coach",modelUrl:"data:`.
function keyFromContext(before) {
  const prop = before.match(/["']?([\w$./@-]+)["']?\s*:\s*(?:new URL\(\s*)?["'`]$/);
  const id = before.match(/\bid\s*:\s*["']([^"']+)["'][^{}]*$/);
  if (prop && id && prop[1] !== 'id') return `${id[1]}#${prop[1]}`;
  if (prop) return prop[1];
  const assign = before.match(/(?:\b(?:const|let|var)\s+|[,;]\s*)([\w$]+)\s*=\s*(?:new URL\(\s*)?["'`]$/);
  if (assign) return `var:${assign[1]}`;
  return null;
}

// Each occurrence of `data:<mime>;base64,<payload>`; payloads shared by several occurrences
// (some builds embed a second copy of the page) are grouped by their SHA-256.
export function findDataUris(html) {
  const found = [];
  let pos = 0;
  for (;;) {
    const at = html.indexOf('data:', pos);
    if (at < 0) break;
    const semi = html.indexOf(';base64,', at);
    const mime = semi > at && semi - at < 80 ? html.slice(at + 5, semi) : null;
    if (!mime || !/^[\w.+-]+\/[\w.+-]+$/.test(mime)) { pos = at + 5; continue; }
    const start = semi + 8;
    let end = start;
    while (end < html.length) {
      const code = html.charCodeAt(end);
      if (code >= 128 || !B64[code]) break;
      end++;
    }
    if (end - start >= 16) {
      found.push({ mime, uriStart: at, start, end, key: keyFromContext(html.slice(Math.max(0, at - 240), at)) });
    }
    pos = end;
  }
  return found;
}

export function groupAssets(html, occurrences) {
  const byHash = new Map();
  for (const o of occurrences) {
    const payload = html.slice(o.start, o.end);
    const hash = sha256(payload);
    let a = byHash.get(hash);
    if (!a) {
      a = { sha256: hash, mime: o.mime, base64Length: payload.length, keys: [], occurrences: 0 };
      byHash.set(hash, a);
    }
    a.occurrences++;
    if (o.key && !a.keys.includes(o.key)) a.keys.push(o.key);
  }
  return [...byHash.values()];
}

// Replace every base64 payload of at least `min` chars with a fixed token so two builds can be
// compared on code alone.
export function maskPayloads(html, min = 256) {
  const parts = [];
  let last = 0;
  for (const o of findDataUris(html)) {
    if (o.end - o.start < min) continue;
    parts.push(html.slice(last, o.start), '<B64>');
    last = o.end;
  }
  parts.push(html.slice(last));
  return parts.join('');
}

// Top-level <script> blocks, scanned in order so that "<script" strings inside a bundle are skipped.
export function listScripts(html) {
  const scripts = [];
  let pos = 0;
  for (;;) {
    const open = html.indexOf('<script', pos);
    if (open < 0) break;
    const tagEnd = html.indexOf('>', open);
    const close = html.indexOf('</script>', tagEnd);
    if (tagEnd < 0 || close < 0) break;
    const attrs = html.slice(open + 7, tagEnd).trim();
    const head = html.slice(tagEnd + 1, tagEnd + 1 + 200);
    const label = (head.match(/^\s*\/\*\s*([^*]{1,100}?)\s*\*\//) || [])[1] || null;
    scripts.push({ offset: open, length: close - tagEnd - 1, attrs, label, marker: html.slice(open, tagEnd + 1 + (label ? head.indexOf('*/') + 2 : 0)) });
    pos = close + 9;
  }
  return scripts;
}
