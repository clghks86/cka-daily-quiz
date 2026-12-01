import json, subprocess, time
repo='repos/clghks86/cka-daily-quiz'
head='4af331ee2e031a85e75c1f6bd6630eae83ada053'
body={'base_tree': head, 'tree': [
    {'path':'2026-12-02.html','mode':'100644','type':'blob','sha':'e7fe746'},
    {'path':'index.html','mode':'100644','type':'blob','sha':'446018b'}]}
ok=None
for i in range(15):
    try:
        r=subprocess.run(['gh','api','--method','POST',repo+'/git/trees','--input','-'],
                         input=json.dumps(body),capture_output=True,text=True,timeout=20)
        if r.returncode==0 and r.stdout.strip():
            ok=json.loads(r.stdout); print('tree ok on try',i+1); break
        print(i+1, 'fail', (r.stderr or r.stdout)[:80].strip())
    except subprocess.TimeoutExpired:
        print(i+1,'timeout')
    time.sleep(2)
if ok:
    open('_treesha.txt','w').write(ok['sha'])
    print(ok['sha'])
