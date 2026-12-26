"""Release ledger for the batch. Never talks to a platform itself: it decides which of the 12 rows still
needs an upload, and records remote IDs, so a restart can't create a second post.
  python3 schedule.py plan <media dir>   build/refresh manifest.json and run the dry-run assertions
  python3 schedule.py test               restart-after-timeout test against a fake remote
  python3 schedule.py next | show
  python3 schedule.py set <film> <youtube|instagram> key=value ..."""
import json,os,sys,hashlib,subprocess,datetime as dt
from zoneinfo import ZoneInfo
from content import F,DATE
H=os.path.dirname(os.path.abspath(__file__)); M=H+'/manifest.json'
ACC={'youtube':'UCThJbK3itKDF31XvyN6oaDw','instagram':'29547455284889336'}
SLOT=['06:30','10:00','13:00','16:00','19:00','22:00']; UTC=['01:00','04:30','07:30','10:30','13:30','16:30']
DONE={'scheduled on the platform','queued on a verified worker','published and verified'}
now=lambda: dt.datetime.now(dt.timezone.utc)
def save(r,p=M):
    t=p+'.tmp'; json.dump(r,open(t,'w'),indent=1); os.replace(t,p)
def load(p=M): return json.load(open(p)) if os.path.exists(p) else []
def plan(media):
    old={(r['film'],r['platform']):r for r in load()}; out=[]
    for k,d in F.items():
        for pf in ACC:
            f=f'{media}/{k}-{pf}.mp4'; h=hashlib.sha256(open(f,'rb').read()).hexdigest()
            r=old.get((k,pf),{'film':k,'platform':pf,'status':'rendered','remote_id':None,'job_id':None,'attempts':0,'last_check':None})
            assert not(r['status'] in DONE and r['sha256']!=h),f'{k} {pf}: media changed after scheduling'
            r.update(n=d['n'],account=ACC[pf],file=os.path.basename(f),sha256=h,ist=f"{DATE} {d['ist']}",utc=d['utc'],title=d['title']); out.append(r)
    check(out,media); save(out); return out
def check(R,media=None):
    assert len(R)==12 and len({(r['film'],r['platform']) for r in R})==12
    assert len({r['film'] for r in R})==6 and all({r['platform'] for r in R if r['film']==k}==set(ACC) for k in F)
    assert all(r['account']==ACC[r['platform']] for r in R) and len({r['utc'] for r in R})==6
    for r in R:
        t=dt.datetime.fromisoformat(r['utc'].replace('Z','+00:00')); i=r['n']-1
        assert t>now(),'slot is in the past'; assert t.strftime('%H:%M')==UTC[i]
        l=t.astimezone(ZoneInfo('Asia/Kolkata')); assert l.strftime('%Y-%m-%d %H:%M')==r['ist']==f'{DATE} {SLOT[i]}'
        if media:
            p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f"{media}/{r['file']}"])); v,a=p['streams'][:2]
            assert (v['width'],v['height'],v['codec_name'],v['r_frame_rate'],a['codec_name'],a['sample_rate'])==(1080,1920,'h264','30/1','aac','48000'); assert 24<=float(p['format']['duration'])<=40
    ids=[r['remote_id'] for r in R if r['remote_id']]; assert len(ids)==len(set(ids)),'duplicate remote id'
    assert len({r['sha256'] for r in R})==12
def step(R,row,remote,path,limit=3):
    """One safe attempt. The remote is always asked first, so an upload that landed before a timeout is adopted, not repeated."""
    if row['status'] in DONE: return 'skip'
    found=remote.find(row)
    if found: row.update(remote_id=found,status='scheduled on the platform',last_check=now().isoformat(timespec='seconds')); save(R,path); return 'adopted'
    if row['attempts']>=limit: row['status']='blocked'; save(R,path); return 'blocked'
    if dt.datetime.fromisoformat(row['utc'].replace('Z','+00:00'))<=now(): row['status']='failed'; save(R,path); return 'missed, not published late'
    row['attempts']+=1; row['status']='uploading'; save(R,path)      # recorded before the call
    row.update(remote_id=remote.upload(row),status='scheduled on the platform',last_check=now().isoformat(timespec='seconds')); save(R,path); return 'uploaded'
def test():
    import tempfile
    class Fake:
        def __init__(s): s.posts=[]; s.n=0
        def key(s,r): return (r['film'],r['platform'])
        def find(s,r): return next((i for i,k in s.posts if k==s.key(r)),None)
        def upload(s,r):
            s.n+=1; i=f'id{s.n}'
            if s.n==9: raise TimeoutError('lost before arrival')
            s.posts.append((i,s.key(r)))
            if s.n==4: raise TimeoutError('landed, reply lost')
            return i
    R=[dict(film=k,platform=p,n=d['n'],account=ACC[p],utc=d['utc'],ist=f"{DATE} {d['ist']}",status='rendered',remote_id=None,attempts=0,sha256=k+p,last_check=None) for k,d in F.items() for p in ACC]
    path=tempfile.mktemp(); save(R,path); fake=Fake(); runs=0; log=[]
    while runs<5:
        runs+=1; R=load(path)                                          # a fresh process reads the ledger
        try:
            for r in R: log.append(step(R,r,fake,path))
            break
        except TimeoutError as e: log.append('crash: '+str(e))
    check(R); assert len(fake.posts)==12==len({k for _,k in fake.posts}) and runs==3 and 'adopted' in log; os.remove(path)
    R[0].update(status='rendered',utc='2020-01-01T01:00:00Z'); fake.posts.clear(); assert step(R,R[0],fake,path)=='missed, not published late' and not fake.posts; os.remove(path)
    print(f'restart test passed: {runs} runs, 2 timeouts, 12 posts, 0 duplicates, late slot refused')
if __name__=='__main__':
    c=sys.argv[1]
    if c=='plan': plan(sys.argv[2]); print('dry run passed: 12 rows, 6 films, 2 destinations each, 6 future slots')
    elif c=='test': test()
    elif c=='set':
        R=load(); r=next(r for r in R if (r['film'],r['platform'])==(sys.argv[2],sys.argv[3])); r.update(a.split('=',1) for a in sys.argv[4:]); r['last_check']=now().isoformat(timespec='seconds'); check(R); save(R)
    for r in (load() if c in('show','set') else [r for r in load() if r['status'] not in DONE] if c=='next' else []): print(r['n'],r['platform'],r['ist'],r['status'],r['remote_id'],r['job_id'])
