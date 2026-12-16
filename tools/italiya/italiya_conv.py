import sys,re,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from italiya_map import M,PARTS
D=os.path.join(H,'..','..','content','31-durnoy-vozdukh')
cap={f:c for f,_,c in M}
for f,_,_ in M:
    src=f'{D}/raw/{f}.md'
    if not os.path.exists(src): continue
    t=open(src,encoding='utf-8').read().replace('\r\n','\n')
    m=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S); fm,body=m.group(1),m.group(2)
    title=re.search(r'^title:\s*(.*)$',fm,re.M).group(1).strip()
    title=re.sub(r'^Глава\s+\d+\.\s*','',title) or title
    body='\n'.join(l for l in body.split('\n') if not l.startswith('## Часть'))
    body=re.sub(r'(?m)^---\s*$','* * *',body).strip('\n')+'\n'
    out=['---',f'title: {title}',f'caption: {cap[f]}']
    if f[:2] in PARTS: out.append(f'part: {PARTS[f[:2]]}')
    out.append('---')
    open(f'{D}/{f}.md','w',encoding='utf-8').write('\n'.join(out)+'\n'+body)
    print(f, title)
