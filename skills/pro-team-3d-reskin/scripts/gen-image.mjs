#!/usr/bin/env node
// Generate or edit one concept image outside Codex. Inside Codex, use its built-in image tool instead.
//   node gen-image.mjs --prompt-file prompt.txt --out concept.png [--ref base.png --ref b.png]
//        [--provider auto|codex|openai] [--size 1024x1536] [--model <openai image model>]
// With --ref the FIRST reference is the image to edit (game screenshot or character render);
// later ones are extra references. Default size is portrait 1024x1536 (vertical mobile games);
// pass --size 1536x1024 for landscape games, 1024x1024 for turnaround sheets if preferred.
// auto: Codex CLI (signed in to ChatGPT) first, then the OpenAI Images API when OPENAI_API_KEY is
// set. Exit code 4 means no provider: fall back to Gemini (ck:ai-multimodal) or hand the prompt over.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';

const args = process.argv.slice(2);
const opt = (n, d = null) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const refs = args.flatMap((a, i) => (a === '--ref' ? [path.resolve(args[i + 1])] : []));
const out = opt('--out');
const promptFile = opt('--prompt-file');
if (!out || !promptFile) {
  console.error('Usage: gen-image.mjs --prompt-file prompt.txt --out concept.png [--ref base.png ...] [--provider auto|codex|openai] [--size 1024x1536] [--model name]');
  process.exit(2);
}
for (const r of refs) if (!fs.existsSync(r)) { console.error(`Reference not found: ${r}`); process.exit(2); }
const prompt = fs.readFileSync(promptFile, 'utf8').trim();
const size = opt('--size', '1024x1536');
const codexImages = path.join(os.homedir(), '.codex', 'generated_images');
const isWin = process.platform === 'win32';
const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };

// Windows runs `codex` (a .cmd shim) through cmd.exe, which splits unquoted arguments on spaces.
const shellArg = a => (isWin && /[\s"&|<>^()]/.test(a) ? `"${a.replace(/"/g, '""')}"` : a);

function hasCodex() {
  const r = spawnSync('codex', ['--version'], { encoding: 'utf8', shell: isWin });
  return r.status === 0;
}

function listPngs(dir) {
  const found = new Map();
  if (!fs.existsSync(dir)) return found;
  const walk = d => {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      const p = path.join(d, e.name);
      if (e.isDirectory()) walk(p);
      else if (/\.png$/i.test(e.name)) found.set(p, fs.statSync(p).mtimeMs);
    }
  };
  walk(dir);
  return found;
}

// Codex saves what its image tool makes under ~/.codex/generated_images/<session>/.
// Take the newest PNG that did not exist before this run, so older sessions are never picked.
async function viaCodex() {
  const before = listPngs(codexImages);
  const instruction = [
    'Use your image generation tool to create exactly ONE image, then stop. Do not write code or edit files.',
    `Aspect/size: ${size}.`,
    refs.length ? 'Edit the FIRST attached image: keep its composition, camera, shapes and proportions exactly; change only what the prompt asks. Any other attached images are references.' : '',
    'Image prompt:', prompt,
  ].filter(Boolean).join('\n');
  const cliArgs = ['exec', '--skip-git-repo-check', ...refs.map(r => shellArg(`--image=${r}`))];
  await new Promise((resolve, reject) => {
    const child = spawn('codex', cliArgs, { stdio: ['pipe', 'inherit', 'inherit'], shell: isWin });
    const timer = setTimeout(() => { child.kill(); reject(new Error('codex exec timed out after 10 minutes')); }, 600000);
    child.on('error', reject);
    child.on('exit', code => { clearTimeout(timer); code === 0 ? resolve() : reject(new Error(`codex exec exited with ${code}`)); });
    child.stdin.end(instruction);
  });
  let file = null, newest = -1;
  for (const [p, t] of listPngs(codexImages)) if (!before.has(p) && t > newest) { file = p; newest = t; }
  if (!file) throw new Error(`codex finished but no new image appeared in ${codexImages}`);
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  fs.copyFileSync(file, out);
  return file;
}

async function openAIOnce(model) {
  const key = process.env.OPENAI_API_KEY;
  let res;
  if (refs.length) {
    const form = new FormData();
    form.append('model', model); form.append('prompt', prompt); form.append('size', size);
    for (const r of refs) {
      const type = MIME[path.extname(r).toLowerCase()] || 'image/png';
      form.append('image[]', new Blob([fs.readFileSync(r)], { type }), path.basename(r));
    }
    res = await fetch('https://api.openai.com/v1/images/edits', { method: 'POST', headers: { Authorization: `Bearer ${key}` }, body: form });
  } else {
    res = await fetch('https://api.openai.com/v1/images/generations', {
      method: 'POST', headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model, prompt, size, n: 1 }),
    });
  }
  const j = await res.json();
  if (!res.ok) { const e = new Error(`OpenAI ${model} ${res.status}: ${j.error?.message || JSON.stringify(j)}`); e.status = res.status; e.code = j.error?.code; throw e; }
  const b64 = j.data?.[0]?.b64_json;
  if (!b64) throw new Error('OpenAI response had no image');
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  fs.writeFileSync(out, Buffer.from(b64, 'base64'));
  return `OpenAI ${model}`;
}

// Newest model first; fall back only when the account or API does not know that model.
async function viaOpenAI() {
  const models = opt('--model') ? [opt('--model')] : [process.env.OPENAI_IMAGE_MODEL, 'gpt-image-1.5', 'gpt-image-1'].filter(Boolean);
  let last;
  for (const m of models) {
    try { return await openAIOnce(m); } catch (e) {
      last = e;
      const unknownModel = e.status === 404 || e.code === 'model_not_found' || (/model/i.test(e.message) && (e.status === 400 || e.status === 403));
      if (!unknownModel) throw e;
    }
  }
  throw last;
}

const provider = opt('--provider', 'auto');
const order = provider === 'auto' ? ['codex', 'openai'] : [provider];
const errors = [];
for (const p of order) {
  try {
    if (p === 'codex') { if (!hasCodex()) { errors.push('codex: CLI not found'); continue; } console.log(`image via Codex: ${await viaCodex()} -> ${out}`); process.exit(0); }
    if (p === 'openai') { if (!process.env.OPENAI_API_KEY) { errors.push('openai: OPENAI_API_KEY not set'); continue; } console.log(`image via ${await viaOpenAI()} -> ${out}`); process.exit(0); }
    errors.push(`${p}: unknown provider`);
  } catch (e) { errors.push(`${p}: ${e.message}`); }
}
console.error(`No image provider worked:\n  ${errors.join('\n  ')}`);
process.exit(4);
