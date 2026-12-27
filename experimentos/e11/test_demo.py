"""Controles de contrato sobre datos sintéticos, no evaluación semántica."""
import json, tempfile, unittest
from pathlib import Path
import demo

class DemoTest(unittest.TestCase):
    def run_demo(self,*args):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'out'; d=demo.main([*args,'--salida',str(p)])
            self.assertEqual(json.loads((p/'resultado.json').read_text()),d)
            self.assertIn('EJEMPLO SINTÉTICO',(p/'LEER.html').read_text())
            return d
    def row(self,d,method,path):
        return next(e for m in d['methods'] if m['method']==method for e in m['edges'] if e['path']==path)
    def test_forma_reentrada_sin_evidencia(self):
        d=self.run_demo();e=self.row(d,'forma',['ritual','virtual'])
        self.assertAlmostEqual(e['score'],.7692308);self.assertFalse(e['evidence']);self.assertEqual(e['psi']['compartidos'],0)
        self.assertTrue(self.row(d,'forma',['ritual','virtual','ritual'])['reentry'])
    def test_cooc_con_citas(self):
        d=self.run_demo();e=self.row(d,'cooc',['fuego','incienso'])
        self.assertEqual(e['status'],'coaparición sin evaluar');self.assertEqual([v['id'] for v in e['evidence']],['a01'])
    def test_azar_vocabulario(self):
        d=self.run_demo('--metodos','azar')
        self.assertEqual(len(d['methods'][0]['edges']),2);self.assertTrue(all('24' in r['reason'] for r in d['methods'][0]['residues']))
    def test_ausente(self):
        d=self.run_demo('--semillas','nebulosa','--metodos','bm25')
        self.assertEqual(d['methods'][0]['edges'][0]['status'],'insuficiente')
    def test_fuente_y_umbral(self):
        d=self.run_demo('--fuentes','b','--metodos','forma','--umbrales','forma=0.8')
        self.assertTrue(all(s['source']=='b' for s in d['sources']))
        self.assertFalse(any(e['path']==['ritual','virtual'] for e in d['methods'][0]['edges']))
    def test_reproducibilidad(self):
        d=self.run_demo();e=self.run_demo()
        for m,n in zip(d['methods'],e['methods']):
            self.assertEqual(m['edges'],n['edges']);self.assertEqual(m['residues'],n['residues'])
        self.assertEqual(d['resources']['slm_calls'],0)
    def test_limite(self):
        with self.assertRaises(ValueError):self.run_demo('--ramas','7')
    def test_red_requiere_checkpoint(self):
        with self.assertRaises(ValueError):self.run_demo('--metodos','red')
if __name__=='__main__':unittest.main()
