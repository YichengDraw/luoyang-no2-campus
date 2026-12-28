"""Compact progress and event-driven watching for the three render queues."""
from pathlib import Path
import os,sys,time,argparse,subprocess,json,datetime,statistics,math,shutil
def read(file):
    return json.loads(file.read_text())
q=Path(os.getenv('QUEUE','proof/render_state'))
plan=read(q/'plan.json')
jobs={j['name']:j for j in plan}
kinds=['motion','sphere','photo']
targets={k:sum(len(s['files']) for s in plan if s['name'].startswith(k)) for k in kinds}
full=sum(targets.values());history={}
def gpu():
    r=subprocess.run(['nvidia-smi','--query-gpu=index,memory.used,utilization.gpu','--format=csv,nounits,noheader'],text=True,stdout=subprocess.PIPE,timeout=12)
    return {i:(int(u),int(m)) for i,m,u in (line.split(', ') for line in r.stdout.strip().splitlines())}
def exists(pid):
    return Path('/proc/'+str(pid)).exists()
def survey(detail=False):
    problems=[];report=[];totals=dict.fromkeys(kinds,0);mins=dict.fromkeys(kinds,0)
    active=0;now=time.time()
    info=gpu();work={}
    for f in q.glob('work-*.json'):
        r=read(f);work[r['job']]=r
    for key,j in jobs.items():
        kind=key.split('-')[0];n=len(j['files']);flag=q/(key+'.done')
        if flag.exists():
            rec=read(flag);totals[kind]+=n;mins[kind]+=rec['duration']
        elif key in work:
            rec=work[key];gpu_id=rec['gpu'];active+=1
            replacing=j['parameters'].get('SKIP')==0 or j['parameters'].get('REPLACE')==1
            n0=sum(Path(f).exists() and (not replacing or Path(f).stat().st_mtime>=rec['time']-.5) for f in j['files'])
            totals[kind]+=n0
            t=now-rec['time']
            mins[kind]+=t if n0 else 0.
            a=t/max(n0,1)
            recent=max([rec['time']]+[Path(f).stat().st_mtime for f in j['files'] if Path(f).exists()])
            if rec.get('pid') and not exists(rec['pid']) and not flag.exists() and now-recent>6:problems.append(key+' exited before completion')
            if now-recent>max(480,3.7*min(160,t/max(1,n0))):problems.append(key+' stalled '+str(round(now-recent))+'s')
            u,m=info.get(gpu_id,(0,0))
            if u>0:history[gpu_id]=now
            if now-history.setdefault(gpu_id,now)>330:problems.append(key+' idle GPU')
            log=Path(rec['log'])
            if log.exists():
                with log.open('rb') as fh:
                    fh.seek(max(0,log.stat().st_size-1350));s=fh.read().decode(errors='ignore')
                for x in ['Traceback','Out of memory','Failed to allocate','CUDA error','GPU out of memory','Segmentation fault','NVIDIA CUDA: Error']:
                    if x in s:problems.append(key+' '+x)
            if detail:report.append(f'[L40S {gpu_id}] {key} {n0}/{n} {round(a,1) if n0 else "—"} s/image {u}% {m}MiB')
    avg={'sphere':72,'photo':57,'motion':24.8}
    left=0
    for kind,n in targets.items():
        # Smooth early estimates while the first indoor samples arrive.
        prior={'sphere':40,'photo':22,'motion':300}[kind]
        cost=(mins[kind]+prior*avg[kind])/(totals[kind]+prior)
        left+=cost*(n-totals[kind])
    missing=full-sum(totals.values())
    count=len([f for f in Path('logs').glob(os.getenv('OWNER','ly2prod*')+'.pid') if exists(f.read_text().strip())])
    if count==0 and missing:problems.append('queue exhausted with '+str(missing)+' missing')
    space=shutil.disk_usage(q).free//1024**3
    if space<18:problems.append('output SSD remaining '+str(space)+'GiB')
    end=datetime.datetime.fromtimestamp(now+left/max(count,1)+8*3600,tz=datetime.timezone.utc)
    if detail:
        print('\n'.join(sorted(report)))
        print(' '.join(f'{k} {totals[k]}/{targets[k]}' for k in kinds),f'ETA {end:%m-%d %H:%M} CST active={count} storage={space}GiB')
        if problems:print('ALERT',problems)
    return totals,problems
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--wait',type=float,default=0);ap.add_argument('--for-job',default='')
    ap.add_argument('--motion',type=int,default=0);ap.add_argument('--sphere',type=int,default=0);ap.add_argument('--photo',type=int,default=0)
    par=ap.parse_args();until=time.monotonic()+par.wait;faults=0
    while par.wait>0:
        amounts,errors=survey()
        faults=faults+1 if errors else 0
        if faults or time.monotonic()>=until or sum(amounts.values())==full:break
        if par.for_job and all((q/(k+'.done')).exists() for k in par.for_job.split(',')):break
        if any(getattr(par,k) and amounts[k]>=getattr(par,k) for k in kinds):break
        time.sleep(min(24.,max(0,until-time.monotonic())))
    survey(True)
