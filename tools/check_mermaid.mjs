// Render every fenced Mermaid diagram; parser/render errors exit nonzero.
import { readdir, readFile, mkdir, writeFile } from 'node:fs/promises';
import { spawnSync } from 'node:child_process';
import { join } from 'node:path';

async function files(directory) {
  const entries = await readdir(directory, { withFileTypes: true });
  const nested = await Promise.all(entries.map(e => e.isDirectory()
    ? files(join(directory, e.name)) : [join(directory, e.name)]));
  return nested.flat().filter(p => p.endsWith('.md'));
}
await mkdir('dist/diagrams', { recursive: true });
let count = 0;
for (const file of await files('docs')) {
  const source = await readFile(file, 'utf8');
  for (const match of source.matchAll(/```mermaid\n([\s\S]*?)```/g)) {
    const base = `dist/diagrams/${++count}`;
    await writeFile(`${base}.mmd`, match[1]);
    const rendered = spawnSync('npx', ['--no-install', 'mmdc', '-i', `${base}.mmd`,
      '-o', `${base}.svg`, '-b', 'transparent',
      ...(process.env.CI ? ['-p', 'tools/puppeteer-ci.json'] : [])],
      { encoding: 'utf8', timeout: 30000 });
    if (rendered.status !== 0) {
      process.stderr.write(`${file}: ${rendered.stderr}\n`);
      process.exit(1);
    }
  }
}
if (!count) throw new Error('No diagrams found');
console.log(`PASS rendered ${count} Mermaid diagrams`);
