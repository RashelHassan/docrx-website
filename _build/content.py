"""Reads content/bn.txt and content/en.txt (lines of  key = text)."""
import re,os
PH=re.compile(r'\{(\w+)\}')
def load(path):
    d={}
    for n,line in enumerate(open(path,encoding='utf-8'),1):
        s=line.rstrip('\n')
        if not s.strip() or s.lstrip().startswith('#'): continue
        if '=' not in s: raise SystemExit(f'{path} line {n}: expected "key = text", got: {s[:60]}')
        k,v=s.split('=',1); k=k.strip(); v=v.strip()
        if k in d: raise SystemExit(f'{path} line {n}: key "{k}" appears twice')
        d[k]=v
    return d
def check(bn,en):
    errs=[]
    for k in sorted(set(bn)|set(en)):
        if k not in bn: errs.append(f'bn.txt is missing: {k}')
        elif k not in en: errs.append(f'en.txt is missing: {k}')
        elif set(PH.findall(bn[k]))!=set(PH.findall(en[k])): errs.append(f'{k}: the {{words}} in curly brackets differ between bn.txt and en.txt')
    if errs: raise SystemExit('\n'.join(errs[:30]))
