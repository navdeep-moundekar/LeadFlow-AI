from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import sqlite3,json,joblib,pandas as pd,numpy as np,time,datetime,math
from train import FEATURES,NUM,CAT
ROOT=Path(__file__).resolve().parent
app=FastAPI(title='LeadFlow AI',version='1.0'); app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
model=joblib.load(ROOT/'artifacts/model.joblib'); metrics=json.loads((ROOT/'artifacts/metrics.json').read_text())
def db():
 c=sqlite3.connect(ROOT/'artifacts/crm.db'); c.row_factory=sqlite3.Row; return c
def init():
 with db() as c:
  c.executescript('CREATE TABLE IF NOT EXISTS leads(id TEXT PRIMARY KEY, region TEXT, rep TEXT, score REAL, historical INTEGER, status TEXT DEFAULT "New", override TEXT, source TEXT, consent TEXT); CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT); CREATE TABLE IF NOT EXISTS events(ts TEXT,kind TEXT,detail TEXT); CREATE TABLE IF NOT EXISTS checks(ts TEXT, result TEXT);')
  c.execute('INSERT OR IGNORE INTO settings VALUES (?,?)',('phase','shadow'))
  if not c.execute('SELECT count(*) FROM leads').fetchone()[0]:
   d=pd.read_csv(ROOT/'artifacts/holdout.csv'); rng=np.random.default_rng(42)
   for _,r in d.iterrows():
    i=int(rng.integers(60)); c.execute('INSERT INTO leads(id,region,rep,score,historical,source,consent) VALUES (?,?,?,?,?,?,?)',(str(r.lead_id),['North','West','South'][i//20],f'SR{i+1:03}',float(r.score),int(r.historical_converted),str(r['Lead Source']),str(r['Do Not Email'])))
init()
def event(c,kind,detail):c.execute('INSERT INTO events VALUES (?,?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),kind,detail))
@app.get('/')
def home():return FileResponse(ROOT/'static/index.html')
@app.get('/api/metrics')
def get_metrics():return metrics
@app.get('/api/dashboard')
def dashboard():
 with db() as c:
  phase=c.execute('SELECT value FROM settings WHERE key="phase"').fetchone()[0]; rows=[dict(r) for r in c.execute('SELECT region,count(*) total,sum(score>=75) high,sum(status!="New") acted,sum(status="Converted") converted FROM leads GROUP BY region')]; events=[dict(r) for r in c.execute('SELECT * FROM events ORDER BY rowid DESC LIMIT 20')]; checks=c.execute('SELECT result FROM checks ORDER BY rowid DESC LIMIT 1').fetchone()
 return {'phase':phase,'regions':rows,'events':events,'checks':json.loads(checks[0]) if checks else None}
@app.get('/api/leads')
def leads(region:str='',q:str='',limit:int=100):
 with db() as c:
  phase=c.execute('SELECT value FROM settings WHERE key="phase"').fetchone()[0]; rows=[dict(r) for r in c.execute('SELECT id,region,rep,score,status,override,source,consent FROM leads WHERE (?="" OR region=?) AND id LIKE ? ORDER BY id LIMIT ?', (region,region,'%'+q+'%',min(max(limit,1),500)))]
 for r in rows:
  if phase=='shadow' or (phase=='pilot' and r['region']!='North'):r['score']=None
 return rows
@app.post('/api/leads/{id}/action')
def action(id:str,p:dict):
 status=p.get('status'); reason=str(p.get('override','')).strip()
 if status not in ['New','Contacted','Qualified','Converted','Lost']:raise HTTPException(400,'Invalid status')
 with db() as c:
  if not c.execute('UPDATE leads SET status=?,override=? WHERE id=?',(status,reason,id)).rowcount:raise HTTPException(404,'Unknown lead')
  event(c,'sales_action',id+' → '+status)
 return {'ok':True}
@app.get('/api/schema')
def schema():
 d=pd.read_csv(ROOT/'data/Lead Scoring.csv'); return {'numeric':NUM,'categorical':{k:sorted(d[k].dropna().astype(str).unique().tolist()) for k in CAT}}
@app.post('/api/predict')
def predict(p:dict):
 t=time.perf_counter(); row={}
 for k in FEATURES:
  v=p.get(k); v=None if v in ('','Select',None) else v
  if k in NUM and v is not None:
   try:v=float(v); assert math.isfinite(v) and v>=0
   except:raise HTTPException(400,'Invalid numeric feature: '+k)
  row[k]=np.nan if v is None else v
 if all(pd.isna(v) for v in row.values()):raise HTTPException(400,'Provide at least one feature')
 s=round(float(model.predict_proba(pd.DataFrame([row]))[0,1])*100,2); ms=round((time.perf_counter()-t)*1000,2)
 with db() as c:event(c,'prediction',f'v1.0 | {ms} ms')
 return {'score':s,'priority':'High' if s>=75 else 'Medium' if s>=40 else 'Low','latency_ms':ms,'version':'v1.0'}
@app.post('/api/checks')
def checks(p:dict):
 scenario=p.get('scenario','baseline'); d=pd.read_csv(ROOT/'data/Lead Scoring.csv').replace('Select',np.nan); expected=len(d); age=0
 if scenario=='schema':d=d.drop(columns=[NUM[0]])
 if scenario=='missing':d.loc[:2000,NUM[0]]=np.nan
 if scenario=='volume':d=d.iloc[:4000]
 if scenario=='stale':age=30
 if scenario=='drift':d[NUM[1]]=d[NUM[1]]*3
 missing=[k for k in FEATURES if k not in d]; rates={k:float(d[k].isna().mean()) for k in FEATURES if k in d}; drift=abs(float(d[NUM[1]].median())-float(pd.read_csv(ROOT/'data/Lead Scoring.csv')[NUM[1]].median()))/max(1,float(pd.read_csv(ROOT/'data/Lead Scoring.csv')[NUM[1]].median()))
 result={'scenario':scenario,'schema_ok':not missing,'missing_columns':missing,'freshness_hours_simulated':age,'volume':len(d),'volume_ok':abs(len(d)/expected-1)<=.2,'missing_ok':all(v<=metrics['missing'][k]+.05 for k,v in rates.items()),'missing_rates':rates,'drift_relative_median':drift,'drift_ok':drift<=.2}; result['pass']=result['schema_ok'] and age<=24 and result['volume_ok'] and result['missing_ok'] and result['drift_ok']
 with db() as c:c.execute('INSERT INTO checks VALUES (?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),json.dumps(result))); event(c,'pipeline_check',scenario+': '+str(result['pass']))
 return result
@app.post('/api/rollout')
def rollout(p:dict):
 target=p.get('phase');
 with db() as c:
  current=c.execute('SELECT value FROM settings WHERE key="phase"').fetchone()[0]; check=c.execute('SELECT result FROM checks ORDER BY rowid DESC LIMIT 1').fetchone()
  if target!='shadow':
   if (current,target) not in [('shadow','pilot'),('pilot','full')]:raise HTTPException(400,'Advance one phase at a time')
   if not check or not json.loads(check[0])['pass'] or not p.get('approved'):raise HTTPException(400,'Passing pipeline check and explicit UAT/owner approval required')
  c.execute('UPDATE settings SET value=? WHERE key="phase"',(target,)); event(c,'rollout',current+' → '+target)
 return {'phase':target}
@app.get('/api/experiment')
def experiment(baseline:float=.385, lift:float=.1, daily:int=100):
 if not 0<baseline<1 or not 0<lift or baseline*(1+lift)>=1 or daily<1:raise HTTPException(400,'Invalid assumptions')
 p1=baseline;p2=p1*(1+lift);m=(p1+p2)/2;n=math.ceil((1.96*math.sqrt(2*m*(1-m))+.8416*math.sqrt(p1*(1-p1)+p2*(1-p2)))**2/(p2-p1)**2)
 return {'per_arm':n,'total':2*n,'days':math.ceil(2*n/daily),'target':p2,'alpha':.05,'power':.8}
