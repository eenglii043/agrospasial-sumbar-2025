"""python -m unittest discover -s tests (requires httpx)."""
import unittest
from fastapi.testclient import TestClient
from app import app, load_results
class TestDashboard(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_home(self):
        r=self.client.get('/'); self.assertEqual(r.status_code,200); self.assertIn('role="tablist"',r.text); self.assertNotIn('<aside',r.text)
    def test_kernel(self):
        d=load_results();code=d['rows'][0]['kode'];r=self.client.get('/api/kernel',params={'code':code,'bandwidth':d['bw']});self.assertEqual(r.status_code,200)
        w=r.json()['weights'];self.assertEqual(len(w),19)
        for a in w:
            i=next(i for i,row in enumerate(d['rows']) if row['kode']==a['code']);self.assertAlmostEqual(a['weight'],d['weights'][0][i],places=12)
        self.assertEqual(self.client.get('/api/kernel',params={'code':code,'bandwidth':0}).status_code,422)
    def test_download(self):
        for path in ('source','results'): self.assertEqual(self.client.get('/api/download/'+path).status_code,200)
    def test_assets(self):
        for path in ('style.css','dashboard.js'): self.assertEqual(self.client.get('/assets/'+path).status_code,200)
