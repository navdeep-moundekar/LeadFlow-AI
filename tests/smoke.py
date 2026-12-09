from fastapi.testclient import TestClient
from app import app
c=TestClient(app)
assert c.get('/').status_code==200
assert c.get('/api/metrics').json()['test_rows']==1848
assert c.post('/api/rollout',json={'phase':'shadow'}).status_code==200
assert all(x['score'] is None for x in c.get('/api/leads').json())
for scenario in ['schema','missing','volume','stale','drift']:
 assert not c.post('/api/checks',json={'scenario':scenario}).json()['pass']
assert c.post('/api/checks',json={'scenario':'baseline'}).json()['pass']
assert c.post('/api/rollout',json={'phase':'pilot','approved':True}).status_code==200
assert all(x['score'] is None for x in c.get('/api/leads?region=West').json())
assert all(x['score'] is not None for x in c.get('/api/leads?region=North').json())
assert c.post('/api/rollout',json={'phase':'full','approved':True}).status_code==200
assert c.post('/api/rollout',json={'phase':'shadow'}).status_code==200
assert 0<=c.post('/api/predict',json={'TotalVisits':5}).json()['score']<=100
assert c.get('/api/experiment').json()['per_arm']>0
print('Smoke tests passed')
