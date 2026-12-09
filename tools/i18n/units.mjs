import fs from 'fs';
import { normKey } from '/home/claude/work/kyrgyz-rating/web/src/i18n.js';
const CYR=/[А-Яа-яЁё]/;
const bodies=JSON.parse(fs.readFileSync('bodies.json','utf8'));
const SPL=/(?<=[.;:!?])\s+(?=[А-ЯЁA-Z0-9«(−–-])/;
const units=new Map();
const add=(s)=>{ s=s.trim(); if(!s||!CYR.test(s)) return; const {k}=normKey(s); if(!units.has(k)) units.set(k,s); };
for (const b of bodies) {
  const s=b.trim();
  const parts=s.split(SPL);
  if (parts.length>1) parts.forEach(add); else add(s);
}
const arr=[...units.entries()].map(([k,ex])=>({k,ex}));
arr.sort((a,b)=>a.k.localeCompare(b.k,'ru'));
fs.writeFileSync('units.json',JSON.stringify(arr));
console.log('units',arr.length,'chars',arr.reduce((a,b)=>a+b.k.length,0));
const L=[0,0,0,0]; for(const u of arr){const n=u.k.length; L[n<40?0:n<120?1:n<300?2:3]++;} console.log('len buckets <40,<120,<300,>=300',L);
