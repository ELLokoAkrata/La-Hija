import os, pathlib, tempfile, unittest
from unittest.mock import patch, Mock
import laboratorio as L
class Tests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(L.exact_calc('37+86'),'123')
        self.assertEqual(L.exact_calc('0.1+0.2'),'3/10')
        self.assertEqual(L.exact_calc('1.0000000000000001-1'),'1/10000000000000000')
        self.assertEqual(L.exact_calc('(7-2)/3'),'5/3')
    def test_block_unsafe_math(self):
        for s in ['__import__("os")','2**100','1/0','1;2','a+1']:
            with self.subTest(s=s),self.assertRaises(L.LabError):L.exact_calc(s)
    def test_config(self):
        L.Config().validate()
        for k,v in [('context',9000),('temperature',-1),('max_tokens',800),('threads',0),('repeat',9)]:
            c=L.Config();setattr(c,k,v)
            with self.assertRaises(L.LabError):c.validate()
    def test_search(self):
        c=L.Corpus()
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'x.txt';p.write_text('Memoria JSON y SQLite. Una antena ocre.',encoding='utf8')
            self.assertEqual(c.load(p),1);self.assertEqual(c.search('sqlite')[0]['id'],'F0001')
            self.assertEqual(c.search('zzzzzz'),[])
            self.assertTrue(c.search('"sqlite" OR --')); self.assertIsInstance(c.cooc('memoria'),list)
    def test_tool(self):
        c=L.Corpus();self.assertEqual(L.run_tool({'function':{'name':'sumar','arguments':'{"a":37,"b":86}'}},c),123)
        for name,args in [('shell','{}'),('sumar','{"a":true,"b":2}'),('sumar','{"a":1,"b":2,"c":3}'),('buscar_corpus','{"termino":""}')]:
            with self.assertRaises(L.LabError):L.run_tool({'function':{'name':name,'arguments':args}},c)
    def test_discover(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);(p/'a.gguf').write_bytes(b'GGUF'+b'x'*1025);(p/'bad.gguf').write_bytes(b'x'*2000)
            models,kits=L.discover([p]);self.assertEqual(models,[(p/'a.gguf').resolve()])
            with self.assertRaises(L.LabError):L.validate_model(p/'bad.gguf')
    def test_manifest_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'a.gguf';p.write_bytes(b'GGUF'+b'x'*1000)
            (p.parent/'SHA256-modelo.json').write_text('{"model":"a.gguf","model_sha256":"incorrecto"}')
            with self.assertRaises(L.LabError):L.validate_model(p)
    def test_ram_before_load(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'a.gguf';p.write_bytes(b'GGUF')
            s=L.Server(p,p,L.Config())
            with patch.object(L,'available',return_value=.90),patch.object(L.subprocess,'Popen') as sp:
                with self.assertRaises(L.LabError):s.start()
                sp.assert_not_called()
    def test_guard_during(self):
        p=pathlib.Path('unused')
        s=L.Server(p,p,L.Config())
        with patch.object(L,'available',return_value=.5),patch.object(s,'_stop_child') as kill:
            s.monitor();kill.assert_called_once();self.assertIn('RAM',s.violation)
    def test_process_policy(self):
        with patch.object(L.os,'name','nt'),patch.object(L,'own_user',return_value='user'):
            a={'pid':124,'name':'chrome.exe','username':'user','create_time':12}
            self.assertTrue(L.close_eligible(a,set()))
            self.assertFalse(L.close_eligible(a,{124}))
            self.assertFalse(L.close_eligible(dict(a,name='MsMpEng.exe'),set()))
            self.assertFalse(L.close_eligible(dict(a,username='SYSTEM'),set()))
    def test_close_requires_exact_confirmation(self):
        a={'pid':432,'name':'chrome.exe','username':'user','create_time':12}
        with patch.object(L,'close_eligible',return_value=True),patch.object(L,'protected_pids',return_value=set()),patch.object(L,'request_windows_close') as close:
            with self.assertRaises(L.LabError):L.close_selected(a,'si')
            close.assert_not_called()
    def test_stale_pid(self):
        a={'pid':432,'name':'chrome.exe','username':'user','create_time':12}
        proc=Mock();proc.create_time.return_value=13
        with patch.object(L,'close_eligible',return_value=True),patch.object(L,'protected_pids',return_value=set()),patch.object(L.psutil,'Process',return_value=proc),patch.object(L,'request_windows_close') as close:
            with self.assertRaises(L.LabError):L.close_selected(a,'CERRAR 432')
            close.assert_not_called()
    def test_confirmed_close_calls_only_wm_close(self):
        a={'pid':432,'name':'chrome.exe','username':'user','create_time':12}
        proc=Mock(pid=432);proc.create_time.return_value=12;proc.name.return_value='chrome.exe';proc.username.return_value='user'
        with patch.object(L,'close_eligible',return_value=True),patch.object(L,'protected_pids',return_value=set()),patch.object(L,'own_user',return_value='user'),patch.object(L.psutil,'Process',return_value=proc),patch.object(L,'request_windows_close',return_value=1) as close:
            self.assertEqual(L.close_selected(a,'CERRAR 432'),1);close.assert_called_once_with(432);proc.terminate.assert_not_called()

class BatchTests(unittest.TestCase):
    def group(self,name,rss,keep=False,pid=10):
        return dict(name=name,rss=rss,keep=keep,windows=[dict(pid=pid,name=name,username='user',create_time=1,rss=rss)])
    def test_plan_excludes_reserved_and_stops_at_estimate(self):
        g=[self.group('chrome.exe',900,True,1),self.group('discord.exe',300,False,2),self.group('teams.exe',200,False,3),self.group('steam.exe',100,False,4)]
        self.assertEqual([x['name'] for x in L.propose_apps(g,400)],['discord.exe','teams.exe'])
        self.assertEqual([x['name'] for x in L.propose_apps(g,800)],['discord.exe','teams.exe','steam.exe'])
        self.assertEqual(L.propose_apps(g,0),[])
    def test_groups_windows_and_eligibility(self):
        rows=[dict(pid=1,name='chrome.exe',rss=100,create_time=1),dict(pid=2,name='chrome.exe',rss=200,create_time=1),dict(pid=3,name='teams.exe',rss=150,create_time=1),dict(pid=4,name='defender.exe',rss=999,create_time=1),dict(pid=5,name='discord.exe',rss=70,create_time=1)]
        with patch.object(L,'close_eligible',side_effect=lambda i,b:i['pid'] not in b and i['pid']!=4):
            g=L.app_groups(rows,{1,3,4},set())
        self.assertEqual([x['name'] for x in g],['chrome.exe','teams.exe'])
        self.assertEqual(g[0]['rss'],300);self.assertTrue(g[0]['keep']);self.assertEqual([x['pid'] for x in g[0]['windows']],[1])
    def test_cancelled_batch_never_closes(self):
        with patch.object(L,'close_selected') as c:
            with self.assertRaises(L.LabError):L.batch_close([self.group('teams.exe',150)],'si',1.85,measure=lambda:1)
            c.assert_not_called()
    def test_already_enough_never_closes(self):
        with patch.object(L,'close_selected') as c:
            r=L.batch_close([self.group('teams.exe',150)],'CERRAR LOTE',1.85,measure=lambda:2,emit=lambda x:None)
            c.assert_not_called();self.assertEqual(r['attempted'],[])
    def test_batch_stops_when_real_margin_reached(self):
        state={'ram':1.3}
        def close(info,conf,blocked):
            state['ram']=1.9
            return 1
        with patch.object(L,'close_selected',side_effect=close) as c:
            r=L.batch_close([self.group('teams.exe',300,pid=10),self.group('discord.exe',300,pid=20)],'CERRAR LOTE',1.85,measure=lambda:state['ram'],sleep=lambda x:None,emit=lambda x:None)
            self.assertEqual(c.call_count,1);self.assertEqual(r['attempted'],['teams.exe']);self.assertEqual(r['after'],1.9)
    def test_no_unapproved_groups_if_ram_stays_low(self):
        g=[self.group('teams.exe',300,pid=40)]
        with patch.object(L,'close_selected',return_value=1) as c:
            r=L.batch_close(g,'CERRAR LOTE',1.85,measure=lambda:1.2,sleep=lambda x:None,emit=lambda x:None)
            self.assertEqual(c.call_count,1);self.assertEqual(r['after'],1.2)
    def test_stale_process_in_batch_omitted(self):
        with patch.object(L,'close_selected',side_effect=L.LabError('PID cambio')) as c:
            r=L.batch_close([self.group('teams.exe',300)],'CERRAR LOTE',1.85,measure=lambda:1.2,sleep=lambda x:None,emit=lambda x:None)
            self.assertEqual(r['sent'],0);self.assertEqual(c.call_count,1)

if __name__=='__main__':unittest.main(verbosity=2)
