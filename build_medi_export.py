import pathlib, hashlib, json, html, zipfile, subprocess
P=pathlib.Path
expected={"README.md":"4232824ca25151b552eb3c8244ae6f914431eba5","preflight.py":"d6c9b73dedabca44be6b8fa27dc6ba1910f0e824","pr_preflight.py":"43dccaea3e5e8256b2c3e25025844db746a6251d","local_evidence.py":"4f7b19896d7cbd01c74b7c58c5097e64726c94f8",".github/workflows/adr-pr.yml":"7fdeb3f240b6d80f908411cc0e7ad0c4f826c142",".github/workflows/adr-semantic.yml":"8bd7e9f7fd9fc9326ee8a840685f20b4030b8dc7","docs/evidence/adr-live-matched-pair.md":"3276fd24bd65c515d8406853c7f003b9d6cb76b6","docs/research/r10/README.md":"004f528b574800ab905000cf9359c701e16c14c8"}
raw={}
for p,h in expected.items():
    b=subprocess.check_output(['git','show','94ce5e4a8529956fba7ffc91f9f1db190827930d:'+p])
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,p
    raw[p]=b
out=P('export');out.mkdir(exist_ok=True)
def page(title,body):
    return '<!doctype html><html lang="en"><meta charset="utf-8"><title>'+html.escape(title)+'</title><body><h1>'+html.escape(title)+'</h1>'+body+'</body></html>'
def sha(b):return hashlib.sha256(b).hexdigest()
for arm in 'ABC':
    root=out/arm;root.mkdir()
    entries=dict(raw)
    if arm=='B':entries['EVIDENCE.md']=('# Source navigation\n\n'+'\n'.join('- ['+p+']('+p+')' for p in raw)+'\n').encode()
    if arm=='C':entries={'CORPUS.txt':b'\n'.join(('===== BEGIN '+p+' | git blob '+expected[p]+' =====\n').encode()+b+('\n===== END '+p+' =====\n').encode() for p,b in raw.items())}
    with zipfile.ZipFile(out/(arm+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for p,b in entries.items():z.writestr(p,b)
    links=[]
    for i,(p,b) in enumerate(entries.items()):
        name='source-%02d.html'%i
        (root/name).write_text(page(p,'<pre>'+html.escape(b.decode())+'</pre>'),encoding='utf-8')
        links.append('<li><a href="'+name+'">'+html.escape(p)+'</a></li>')
    if arm=='B':
        (root/'source-08.html').write_text(page('Source navigation','<ul>'+''.join(links[:8])+'</ul>'),encoding='utf-8')
    (root/'index.html').write_text(page('Source files','<ul>'+''.join(links)+'</ul>'),encoding='utf-8')
    (root/'robots.txt').write_text('User-agent: *\nAllow: /\n')
    (root/'_headers').write_text('/*\n  X-Robots-Tag: noindex, nofollow\n')
    with zipfile.ZipFile(out/('site-'+arm+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for p in root.iterdir():z.write(p,p.name)
with zipfile.ZipFile(out/'A.zip') as a,zipfile.ZipFile(out/'B.zip') as b:
    assert set(b.namelist())-set(a.namelist())=={'EVIDENCE.md'}
    assert all(a.read(p)==b.read(p)==raw[p] for p in raw)
(out/'manifest.json').write_text(json.dumps({'source_revision':'94ce5e4a8529956fba7ffc91f9f1db190827930d','sources':{p:{'blob':expected[p],'sha256':sha(b)} for p,b in raw.items()},'archives':{p.name:sha(p.read_bytes()) for p in out.glob('*.zip')}},indent=2))
print('PASS: verified source blobs and A/B common bytes')
