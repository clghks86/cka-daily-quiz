import json, subprocess, io, time, sys

def gh(method, path, body=None, label=''):
    last=''
    for i in range(12):
        cmd=['gh','api','--method',method,'repos/clghks86/cka-daily-quiz/'+path]
        try:
            if body is None:
                r=subprocess.run(cmd,capture_output=True,text=True,timeout=20)
            else:
                r=subprocess.run(cmd+['--input','-'],input=json.dumps(body),capture_output=True,text=True,timeout=25)
        except subprocess.TimeoutExpired:
            last='timeout'; time.sleep(2); continue
        if r.returncode==0 and r.stdout.strip():
            try:
                return json.loads(r.stdout)
            except Exception:
                last='badjson'
        else:
            last=(r.stderr or r.stdout)[:120].strip()
        print('  %s try%d: %s' % (label, i+1, last), flush=True)
        time.sleep(2)
    raise SystemExit('%s failed: %s' % (label, last))

head = gh('GET','git/ref/heads/main')['object']['sha']
print('head', head[:7], flush=True)
page = io.open('2026-12-02.html', encoding='utf-8').read()
index = io.open('index.html', encoding='utf-8').read()

bp = gh('POST','git/blobs',{'content':page,'encoding':'utf-8'},'blob-page')['sha']
bi = gh('POST','git/blobs',{'content':index,'encoding':'utf-8'},'blob-index')['sha']
print('blobs', bp[:7], bi[:7], flush=True)

tree = gh('POST','git/trees',{'base_tree':head,'tree':[
    {'path':'2026-12-02.html','mode':'100644','type':'blob','sha':bp},
    {'path':'index.html','mode':'100644','type':'blob','sha':bi}]},'tree')['sha']
print('tree', tree[:7], flush=True)

commit = gh('POST','git/commits',{'message':'Add CKA Day 14 (2026-12-02)','tree':tree,'parents':[head]},'commit')['sha']
print('commit', commit[:7], flush=True)

ref = gh('PATCH','git/refs/heads/main',{'sha':commit,'force':False},'ref')
print('ref now', ref['object']['sha'][:7], flush=True)
