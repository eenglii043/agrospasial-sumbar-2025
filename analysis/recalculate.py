import numpy as np, pandas as pd, json
from scipy import stats, optimize
from scipy.spatial.distance import cdist
from statsmodels.stats.diagnostic import normal_ad, het_breuschpagan
from pathlib import Path
p=Path(__file__).resolve().parents[1]/"data"
D=pd.read_csv(p/'data_gabungan_gwr_2025.csv'); D['produktivitas']=D.produksi_padi/D.luas_panen
n=len(D); y=D.produktivitas.to_numpy(); raw=D[['curah_hujan','luas_panen']].to_numpy(); mu=raw.mean(0); sd=raw.std(0); X=np.c_[np.ones(n),(raw-mu)/sd]; T=np.array([[1,-mu[0]/sd[0],-mu[1]/sd[1]],[0,1/sd[0],0],[0,0,1/sd[1]]]); H=X@np.linalg.pinv(X); b=np.linalg.lstsq(X,y,rcond=None)[0]; yp=H@y; e=y-yp; rss=e@e; sst=((y-y.mean())**2).sum(); df=n-3; C=np.linalg.inv(X.T@X); se=np.sqrt(np.diag(T@C@T.T)*rss/df); bo=T@b; t=bo/se; po=2*stats.t.sf(abs(t),df)
coords=D[['lon','lat']].to_numpy(); dist=cdist(coords,coords); upper=np.linalg.norm(np.ptp(coords,axis=0)); low=upper/1000

def fit(bw,loo=False):
    w=np.exp(-.5*(dist/bw)**2); B=[]; S=[]; V=[]
    for i,wi in enumerate(w):
        wi=wi.copy(); wi[i]=0 if loo else wi[i]; a=np.sqrt(wi); xx=X*a[:,None]
        if np.linalg.matrix_rank(xx)<3:return None
        ci=np.linalg.pinv(xx)*a; B.append(T@ci@y); S.append(X[i]@ci); V.append(np.diag(T@ci@ci.T@T.T))
    return np.array(B),np.array(S),np.array(V)
def cv(bw):
    a=fit(bw,True)
    return float(np.sum((y-a[1]@y)**2)) if a is not None else 1e12
res=optimize.minimize_scalar(cv,bounds=(low,upper),method='bounded',options={'xatol':np.finfo(float).eps**.25}); bw=res.x; B,S,V=fit(bw); pred=S@y; er=y-pred; rg=er@er; v1=np.trace(S); R=(np.eye(n)-S).T@(np.eye(n)-S); edf=np.trace(R); d2=np.trace(R@R); seg=np.sqrt(V*rg/(n-v1)); tg=B/seg; pg=2*stats.t.sf(abs(tg),edf); Wg=np.exp(-.5*(dist/bw)**2)
W=np.divide(1,dist,out=np.zeros_like(dist),where=dist>0); W/=W.sum(1)[:,None]; z=(y-y.mean())/y.std(ddof=1); zx=(raw[:,0]-raw[:,0].mean())/raw[:,0].std(ddof=1); lag=W@z
quad=lambda a,b: ('H' if a>=0 else 'L')+('H' if b>=0 else 'L')
def moran(a):
    a=a-a.mean(); I=a@W@a/(a@a); S0=W.sum(); S1=.5*np.sum((W+W.T)**2); S2=np.sum((W.sum(0)+W.sum(1))**2); K=n*np.sum(a**4)/(a@a)**2; E=-1/(n-1); var=(n*((n*n-3*n+3)*S1-n*S2+3*S0*S0)-K*((n*n-n)*S1-2*n*S2+6*S0*S0))/((n-1)*(n-2)*(n-3)*S0*S0)-E*E; return [float(I),float(stats.norm.sf((I-E)/np.sqrt(var)))]
M=np.eye(n)-H; A=(W+W.T)/2; EI=np.trace(M@A)/df; VI=2/(df*(df+2))*(np.trace(M@A@M@A)-np.trace(M@A)**2/df); ir=e@W@e/rss; pr=stats.norm.sf((ir-EI)/np.sqrt(VI)); ad,adp=normal_ad(e); bp,bpp,*_=het_breuschpagan(e,X); rho,rhop=stats.spearmanr(raw[:,0],y); vif=1/(1-np.corrcoef(raw.T)[0,1]**2); f=(sst-rss)/2/(rss/df); bfc=rss/rg; lmz=(rg/edf)/(rss/df)
for i in range(n):
    D.loc[i,'beta0']=B[i,0];D.loc[i,'beta1']=B[i,1];D.loc[i,'beta2']=B[i,2];D.loc[i,'p1']=pg[i,1];D.loc[i,'p2']=pg[i,2];D.loc[i,'t1']=tg[i,1];D.loc[i,'t2']=tg[i,2];D.loc[i,'pred']=pred[i];D.loc[i,'ols_pred']=yp[i];D.loc[i,'residual']=er[i];D.loc[i,'local_r2']=1-(Wg[i]@er**2)/(Wg[i]@((y-np.average(y,weights=Wg[i]))**2));D.loc[i,'lisa']=quad(z[i],lag[i]);D.loc[i,'biv']=quad(zx[i],lag[i]);D.loc[i,'z']=z[i];D.loc[i,'zx']=zx[i];D.loc[i,'lag']=lag[i]
base=lambda r2,r,a:dict(r2=r2,sse=r,aic=a)
common=lambda r:n*(np.log(r/n)+np.log(2*np.pi)+1)
Sdata=dict(rows=D.to_dict('records'), bw=bw,upper=upper,cv=cv(bw),edf=edf,trace=v1,ols=base(1-rss/sst,rss,common(rss)+8),gwr=base(1-rg/sst,rg,common(rg)+v1),ols_coef=[dict(beta=float(a),se=float(s),t=float(tt),p=float(pp)) for a,s,tt,pp in zip(bo,se,t,po)],ols_f=[f,stats.f.sf(f,2,df)],rho=[rho,rhop],vif=vif,ad=[ad,adp],bp=[bp,bpp],moran=[moran(y),moran(raw[:,0]),moran(raw[:,1]),[ir,pr]],biv=float(zx@lag/n),gof=[[bfc,stats.f.sf(bfc,df,edf)],[lmz,stats.f.cdf(lmz,edf**2/d2,df)]],weights=Wg.tolist(),cvcurve=[[float(k),cv(k)] for k in np.linspace(max(.15,bw*.35),upper,65)])
(p/'results.json').write_text(json.dumps(Sdata,allow_nan=False));print({k:Sdata[k] for k in ['bw','cv','edf','ols','gwr','gof','bp','moran','rho']}); print(D[['kab_kota','produktivitas','p1','p2']].to_string(index=False))
