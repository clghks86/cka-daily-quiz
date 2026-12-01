import json, subprocess, io, time, sys

def gh(args, inp=None, tries=8):
    last=''
    for i in range(tries):
        try:
            r = subprocess.run(['gh','api']+args+(['--input','-'] if inp is not None else []),
                               input=(json.dumps(inp) if inp is not None else None),
                               capture_output=True, text=True, timeout=25)
        except subprocess.TimeoutExpired:
            last='timeout'; time.sleep(1); continue
        if r.returncode==0 and r.stdout.strip():
            try:
                return json.loads(r.stdout)
            except Exception:
                last='badjson'
        else:
            last=(r.stderr or r.stdout)[:120].strip()
        time.sleep(1)
    return {'__error__': last}

repo='repos/clghks86/cka-daily-quiz'
head = gh([repo+'/git/ref/heads/main'])['object']['sha']
print('head', head[:7], flush=True)

page = io.open('2026-12-02.html', encoding='utf-8').read()
index = io.open('index.html', encoding='utf-8').read()

bp = gh(['--method','POST', repo+'/git/blobs'], {'content': page, 'encoding':'utf-8'})
print('page blob', bp.get('sha','ERR')[:7], bp.get('__error__',''), flush=True)
bi = gh(['--method','POST', repo+'/git/blobs'], {'content': index, 'encoding':'utf-8'})
print('index blob', bi.get('sha','ERR')[:7], bi.get('__error__',''), flush=True)
if '__error__' in bp or '__error__' in bi: sys.exit(1)

tree = gh(['--method','POST', repo+'/git/trees'], {'base_tree': head, 'tree': [
    {'path':'2026-12-02.html','mode':'100644','type':'blob','sha':bp['sha']},
    {'path':'index.html','mode':'100644','type':'blob','sha':bi['sha']}]})
print('tree', tree.get('sha','ERR')[:7], tree.get('__error__',''), flush=True)
if '__error__' in tree: sys.exit(1)

commit = gh(['--method','POST', repo+'/git/commits'], {
  'message':'Add CKA Day 14 (2026-12-02)', 'tree': tree['sha'], 'parents':[head]})
print('commit', commit.get('sha','ERR')[:7], commit.get('__error__',''), flush=True)
if '__error__' in commit: sys.exit(1)

ref = gh(['--method','PATCH', repo+'/git/refs/heads/main'], {'sha': commit['sha'], 'force': False})
print('ref now', ref.get('object',{}).get('sha','ERR')[:7], ref.get('__error__',''), flush=True)
