// Liten testserver: node server.mjs [port]. Appen ligger på /, filerna i den här mappen på /_dev/. PRIV=mapp lägger till egna filer, till exempel jag.js.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const APP = process.env.ROT || new URL('../../', import.meta.url).pathname, DEV = new URL('./', import.meta.url).pathname, PRIV = process.env.PRIV || '';
const TYP = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', json: 'application/json', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png', txt: 'text/plain' };
const port = +process.argv[2] || 8123;
http.createServer((q, s) => {
  const u = decodeURIComponent(new URL(q.url, 'http://x').pathname); let f = u.startsWith('/_dev/') ? DEV + u.slice(6) : APP + (u === '/' ? 'index.html' : u.slice(1));
  if (PRIV && !fs.existsSync(f) && fs.existsSync(PRIV + u.slice(1))) f = PRIV + u.slice(1);
  f = path.normalize(f); if (![APP, DEV, PRIV].some(d => d && f.startsWith(d)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.writeHead(404); return s.end('saknas'); }
  s.writeHead(200, { 'content-type': TYP[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(s);
}).listen(port, '127.0.0.1', () => console.log('server', port));
