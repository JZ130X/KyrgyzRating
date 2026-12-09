import json,glob,re,sys,os
keys=json.load(open(os.path.join(os.path.dirname(__file__),'keys_index.json')))
d={}; bad=[]
for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__),'t','*.txt'))):
    for ln in open(f,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if not ln.strip(): continue
        i,_,t=ln.partition('\t')
        i=int(i); k=keys[i]; t=t.replace('\\n','\n')
        if k.count('{#}')!=t.count('{#}') or k.count('{Q}')!=t.count('{Q}'):
            bad.append((f,i,k[:80],t[:80])); continue
        d[k.replace('ШР-','KRAT-A_')]=t.replace('ШР-','KRAT-A_')
d.update(json.load(open(os.path.join(os.path.dirname(__file__),'extra.json'),encoding='utf-8')))
json.dump(d,open(os.path.join(os.path.dirname(__file__),'..','..','web','src','i18n_en.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('entries',len(d),'of',len(keys),'bad',len(bad))
for b in bad[:30]: print(b)
