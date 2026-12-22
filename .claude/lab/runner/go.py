import subprocess,os
from concurrent.futures import ThreadPoolExecutor
L=os.path.dirname(os.path.abspath(__file__))
def f(l):
    a,r,j,d=l.split('\t'); return subprocess.run(['python3',L+'/run_one.py',a,r,j,'--folder',d],capture_output=True,text=True).stdout.strip()
with ThreadPoolExecutor(6) as ex:
    for o in ex.map(f,open(L+'/queue.txt').read().strip().split('\n')): print(o,flush=True)
