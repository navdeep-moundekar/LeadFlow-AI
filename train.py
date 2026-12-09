import pandas as pd, numpy as np, json, joblib
from pathlib import Path
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, brier_score_loss
ROOT=Path(__file__).resolve().parent
NUM=['TotalVisits','Total Time Spent on Website','Page Views Per Visit']
CAT=['Lead Origin','Lead Source','Do Not Email','Do Not Call','Specialization','What is your current occupation','Country','City']
FEATURES=NUM+CAT

def train():
 d=pd.read_csv(ROOT/'data/Lead Scoring.csv').replace('Select',np.nan); X=d[FEATURES]; y=d.Converted
 a,b,c,e=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
 prep=ColumnTransformer([('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUM),('cat',Pipeline([('impute',SimpleImputer(strategy='constant',fill_value='Unknown')),('encode',OneHotEncoder(handle_unknown='ignore'))]),CAT)])
 candidates={'Logistic regression':LogisticRegression(max_iter=1000),'Random forest':RandomForestClassifier(n_estimators=100,min_samples_leaf=8,random_state=42,n_jobs=2)}
 scores={}; models={}
 for name,est in candidates.items():
  p=Pipeline([('prep',prep),('model',est)]); scores[name]=float(cross_val_score(p,a,c,cv=StratifiedKFold(3,shuffle=True,random_state=42),scoring='roc_auc').mean()); models[name]=p
 name=max(scores,key=scores.get); p=models[name].fit(a,c); prob=p.predict_proba(b)[:,1]; pred=prob>=.5
 metrics={'model':name,'version':'v1.0','cv_auc':scores,'roc_auc':roc_auc_score(e,prob),'accuracy':accuracy_score(e,pred),'precision':precision_score(e,pred),'recall':recall_score(e,pred),'f1':f1_score(e,pred),'brier':brier_score_loss(e,prob),'confusion_matrix':confusion_matrix(e,pred).tolist(),'train_rows':len(a),'test_rows':len(b),'conversion_rate':float(y.mean()),'missing':{k:float(X[k].isna().mean()) for k in FEATURES},'score_bins':np.histogram(prob,bins=np.linspace(0,1,11))[0].tolist()}
 (ROOT/'artifacts').mkdir(exist_ok=True); joblib.dump(p,ROOT/'artifacts/model.joblib'); (ROOT/'artifacts/metrics.json').write_text(json.dumps(metrics,indent=2)); out=b.copy(); out['historical_converted']=e; out['score']=np.round(prob*100,2); out['lead_id']=d.loc[b.index,'Lead Number'].astype(str); out.to_csv(ROOT/'artifacts/holdout.csv',index=False); print(json.dumps(metrics,indent=2))
if __name__=='__main__':train()
