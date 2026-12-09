import fs from 'fs';
import { normKey } from '/home/claude/work/kyrgyz-rating/web/src/i18n.js';
const CYR=/[А-Яа-яЁё]/;
const keys=new Map();
const add=(s,src)=>{ if(typeof s!=='string') return; s=s.trim(); if(!s||!CYR.test(s)) return; const {k}=normKey(s); if(!keys.has(k)) keys.set(k,{ex:s,src}); };
// config
const cfg=JSON.parse(fs.readFileSync('web/src/config.json','utf8'));
const walk=(x)=>{ if(Array.isArray(x)) x.forEach(walk); else if(x&&typeof x==='object') Object.values(x).forEach(walk); else add(x,'cfg'); };
walk(cfg);
// engine results
const cases=JSON.parse(fs.readFileSync('tools/cases.json','utf8'));
const E=await import('/tmp/kr_engine.mjs');
let n=0;
for (const c of cases.slice(0,3005)) { let r; try { r=E.compute(c.inputs||c); } catch(e){ continue; } walk2(r); n++; }
function walk2(x){ if(Array.isArray(x)) x.forEach(walk2); else if(x&&typeof x==='object') Object.values(x).forEach(walk2); else add(x,'eng'); }
console.error('cases',n);
// literals in sources
for (const f of fs.readdirSync('web/src')) {
  if(!/\.(jsx?|mjs)$/.test(f) || f.startsWith('i18n') || f==='anketa_templates.js') continue;
  const t=fs.readFileSync('web/src/'+f,'utf8');
  for (const m of t.matchAll(/'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"/g)) add((m[1]??m[2]).replace(/\\'/g,"'").replace(/\\n/g,' '),'src:'+f);
  for (const m of t.matchAll(/`((?:[^`\\]|\\.)*)`/g)) { for (const part of m[1].split(/\$\{(?:[^{}]|\{[^{}]*\})*\}/)) add(part,'tpl:'+f); }
  for (const m of t.matchAll(/>([^<>{}]*[А-Яа-яЁё][^<>{}]*)(?=[<{])/g)) add(m[1],'jsx:'+f);
}
const out=[...keys.entries()].map(([k,v])=>({k,ex:v.ex,src:v.src}));
fs.writeFileSync('/home/claude/i18n/static_keys.json',JSON.stringify(out,null,0));
console.error('keys',out.length,'chars',out.reduce((a,b)=>a+b.k.length,0));
const by={}; for(const o of out){const s=o.src.split(':')[0]; by[s]=(by[s]||0)+1;} console.error(by);
