"""PROJEK SAISN DATA 2026: dashboard penelitian dan API kernel Gaussian."""
import csv, io, json, math
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, FileResponse, Response
ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
app = FastAPI(title='PROJEK SAISN DATA 2026', version='2.1')

def load_results():
    return json.loads((DATA/'results.json').read_text(encoding='utf-8'))

@app.get('/', response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    template = (ROOT/'templates/index.html').read_text(encoding='utf-8')
    payload = json.dumps(load_results(), ensure_ascii=False, allow_nan=False).replace('<','\\u003c')
    return HTMLResponse(template.replace('__DATA__',payload))

@app.get('/assets/{filename}', include_in_schema=False)
def asset(filename: str):
    path = (ROOT/'public/assets'/filename).resolve()
    assets_root = (ROOT/'public/assets').resolve()
    if assets_root not in path.parents and path != assets_root:
        raise HTTPException(404)
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path)

@app.get('/api/results')
def results(): return load_results()

@app.get('/api/health')
def health(): return {'status':'ok','observations':len(load_results()['rows'])}

@app.get('/api/kernel')
def kernel(code: int, bandwidth: float = Query(gt=0,le=100)):
    """Live Gaussian weights only, not model refitting."""
    rows=load_results()['rows']; target=next((r for r in rows if r['kode']==code),None)
    if target is None: raise HTTPException(404,'Wilayah tidak ditemukan')
    weights=[]
    for row in rows:
        distance=math.hypot(row['lon']-target['lon'],row['lat']-target['lat'])
        ratio=distance/bandwidth
        weight=math.exp(-.5*ratio**2) if ratio<40 else 0.0
        weights.append({'code':row['kode'],'name':row['kab_kota'],'distance':distance,'weight':weight})
    return {'target':target['kab_kota'],'bandwidth':bandwidth,'weights':sorted(weights,key=lambda r:r['distance'])}

@app.get('/api/download/source')
def download_source(): return FileResponse(DATA/'data_gabungan_gwr_2025.csv',filename='data_gabungan_gwr_2025.csv',media_type='text/csv')

@app.get('/api/download/results')
def download_results():
    keys='kode kab_kota lon lat curah_hujan luas_panen produksi_padi produktivitas beta0 beta1 beta2 t1 p1 t2 p2 pred ols_pred residual local_r2 lisa biv kelompok_alpha_005'.split()
    out=io.StringIO(); writer=csv.DictWriter(out,fieldnames=keys,extrasaction='ignore');writer.writeheader()
    groups=['Tidak signifikan','Hanya X1','Hanya X2','X1 dan X2']
    for r in load_results()['rows']:
        writer.writerow({**r,'kelompok_alpha_005':groups[int(r['p1']<.05)+2*int(r['p2']<.05)]})
    return Response('\ufeff'+out.getvalue(),media_type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename="hasil_gwr_sumbar_2025.csv"'})

if __name__=='__main__':
    import uvicorn
    uvicorn.run('app:app',host='127.0.0.1',port=8000)
