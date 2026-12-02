// Render the English README with embedded figures. No models are run.
// Install marked locally, or set DXCM_MARKED_MODULE to its module path.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const { marked } = await import(process.env.DXCM_MARKED_MODULE || 'marked');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const md = fs.readFileSync(path.join(root, 'README.md'), 'utf8');
let content = marked.parse(md, { gfm: true, breaks: false });
const sections = [];
content = content.replace(/<h([1-3])>([\s\S]*?)<\/h\1>/g, (all, level, text) => {
  const clean = text.replace(/<[^>]*>/g, '');
  const id = clean.toLowerCase().replace(/&[^;]+;/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  if (level === '2' && /^\d+\./.test(clean)) sections.push({id, text: clean});
  return `<h${level} id="${id}">${text}</h${level}>`;
});
content = content.replace(/<img src="([^"]+)"([^>]*)>/g, (all, src, rest) => {
  if (/^https?:|^data:/.test(src)) return all;
  const bytes = fs.readFileSync(path.resolve(root, src));
  const mime = src.endsWith('.svg') ? 'image/svg+xml' : 'image/png';
  return `<figure><img src="data:${mime};base64,${bytes.toString('base64')}"${rest}></figure>`;
});
content = content.replace(/<table>/g, '<div class="table-wrap"><table>').replace(/<\/table>/g, '</table></div>');
content = content.replace('<p><strong>Main finding:</strong>', '<p class="finding"><strong>Main finding:</strong>');
const nav = sections.map(x => `<a href="#${x.id}">${x.text}</a>`).join('\n');
const css = `
:root{--ink:#17334b;--muted:#52687a;--teal:#11898c;--line:#dae5eb;--paper:#fff;--wash:#f2f6f8}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--wash);color:var(--ink);font:17px/1.75 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.top{background:var(--ink);color:white;padding:18px 30px;display:flex;justify-content:space-between;align-items:center;gap:20px;font-size:13px;letter-spacing:.05em}.top strong{font-size:14px;letter-spacing:.14em}.top a{color:#d4efec;text-decoration:none}
.shell{max-width:1490px;margin:auto;display:grid;grid-template-columns:260px minmax(0,1fr);gap:30px;padding:34px 30px 70px}
aside{position:sticky;top:24px;align-self:start;max-height:calc(100vh - 50px);overflow:auto;font-size:13px;padding:8px 0}aside p{font-size:11px;letter-spacing:.15em;font-weight:750;color:var(--muted)}aside a{display:block;color:var(--muted);padding:7px 10px;text-decoration:none;border-left:2px solid var(--line);line-height:1.45}aside a:hover{color:var(--teal);border-color:var(--teal);background:#e6f0f0}
article{min-width:0;background:var(--paper);border:1px solid var(--line);border-radius:15px;padding:42px 50px;box-shadow:0 12px 35px #17334b07}h1{font-size:46px;line-height:1.12;letter-spacing:-.025em;margin:0 0 18px;max-width:900px}h2{font-size:28px;line-height:1.25;margin:58px 0 20px;padding-top:18px;border-top:1px solid var(--line);scroll-margin-top:20px}h2:first-of-type{font-size:23px;color:var(--teal);margin:0 0 26px;padding:0;border:0}h3{font-size:20px;margin:30px 0 10px}p{margin:16px 0}a{color:#067b80;text-underline-offset:3px}strong{font-weight:720}li{margin:8px 0}blockquote{margin:25px 0;padding:15px 25px;border-left:4px solid var(--teal);background:#eaf5f4;font-size:20px}blockquote p{margin:0}.finding{padding:22px 25px;border:1px solid #d9eae5;border-left:5px solid var(--teal);background:#edf7f4;border-radius:6px}.table-wrap{overflow:auto;margin:24px 0;border:1px solid var(--line);border-radius:8px}table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.5}th,td{padding:13px 15px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left;font-variant-numeric:tabular-nums}th{background:#eaf2f5;font-weight:720}tr:last-child td{border-bottom:0}tr:nth-child(even){background:#f8fbfc}figure{margin:30px 0;padding:12px;border:1px solid #e5edf0;border-radius:10px;background:white}figure img{display:block;width:100%;height:auto}code{font:13px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace;background:#edf2f5;border-radius:4px;padding:2px 5px;overflow-wrap:anywhere}pre{background:#17334b;color:#eaf7f9;padding:21px;border-radius:9px;overflow:auto}pre code{background:transparent;color:inherit;padding:0;overflow-wrap:normal}.standalone{font-size:12px;color:var(--muted);padding-top:20px;border-top:1px solid var(--line);margin-top:48px}.footer{max-width:1490px;margin:auto;padding:0 30px 40px;color:var(--muted);font-size:12px}
@media(max-width:1100px){.shell{grid-template-columns:200px minmax(0,1fr);gap:20px;padding:24px 20px}article{padding:32px}h1{font-size:39px}}
@media(max-width:820px){.shell{display:block;padding:14px}aside{display:none}article{padding:25px 21px;border-radius:10px}h1{font-size:34px}h2{font-size:24px}.top{padding:16px 20px}.top span{display:none}body{font-size:16px}.table-wrap{margin-left:-4px;margin-right:-4px}figure{padding:2px}th,td{padding:10px;font-size:12px}}
@media print{body{background:white;font-size:11pt}.top,aside,.footer{display:none}.shell{display:block;padding:0}article{border:0;box-shadow:none;padding:0}h1{font-size:27pt}h2{font-size:18pt;break-after:avoid}figure,table,blockquote{break-inside:avoid}a{color:inherit}pre{white-space:pre-wrap}figure{padding:0}}
`;
const output = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A clear, evidence-based account of Dexcom financial and alternative-data research, with all model comparisons, confirmation results and Q4 estimates."><title>DXCM Research V2 — From Product Signals to Revenue Estimates</title><style>${css}</style></head><body><header class="top"><strong>RAD PRACTICE / DXCM</strong><span>RESEARCH V2 · DECEMBER 2, 2026</span><a href="reports/q4/DXCM_2026Q4_Forecast_Review.html">Q4 tables →</a></header><div class="shell"><aside aria-label="Contents"><p>THE RESEARCH STORY</p>${nav}</aside><article>${content}<p class="standalone">This HTML includes its figures and can be read on its own. Unzip the complete project package to open its linked notebooks, CSV evidence, detailed guides, and source code.</p></article></div><footer class="footer">English V2 release. Figures use the saved project outputs. Failed comparisons and incomplete evidence are part of the research record.</footer></body></html>`;
fs.writeFileSync(path.join(root, 'README.html'), output);
console.log(JSON.stringify({output:'README.html',sections:sections.length,embeddedFigures:(output.match(/data:image\//g)||[]).length,bytes:Buffer.byteLength(output)}));
