#!/usr/bin/env node
// Copies _shared/bizpeel-rules.md into every skill as
// references/bizpeel-rules.md. A skill is installed on its own, so it has to
// carry its own copy of the rules.
//
//   node scripts/sync-shared-rules.mjs          write the copies
//   node scripts/sync-shared-rules.mjs --check  exit 1 if any copy is stale
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const rules = readFileSync(join(root, '_shared', 'bizpeel-rules.md'), 'utf8');
const check = process.argv.includes('--check');
const skillsDir = join(root, 'skills');

const stale = [];
for (const entry of readdirSync(skillsDir, { withFileTypes: true })) {
  if (!entry.isDirectory()) continue;
  if (!existsSync(join(skillsDir, entry.name, 'SKILL.md'))) continue;
  const target = join(skillsDir, entry.name, 'references', 'bizpeel-rules.md');
  const current = existsSync(target) ? readFileSync(target, 'utf8') : null;
  if (current === rules) continue;
  stale.push(entry.name);
  if (!check) {
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, rules);
  }
}

if (check && stale.length > 0) {
  console.error(`Shared rules out of date in: ${stale.join(', ')}. Run node scripts/sync-shared-rules.mjs`);
  process.exit(1);
}
console.log(stale.length > 0 ? `${check ? 'Stale' : 'Updated'}: ${stale.join(', ')}` : 'All skills carry the current shared rules.');
