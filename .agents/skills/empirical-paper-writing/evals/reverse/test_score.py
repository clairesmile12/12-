import unittest
from score import score,kappa,unique,F

class CounterTests(unittest.TestCase):
    def setUp(self):
        self.cases={i:{'目标':'模拟'} for i in 'ab'}
        self.manifest={i:dict(pair=1,venue='模拟',group='简模') for i in 'ab'}
        self.gold={'a':{'state':'S','anchors':'ABH'},'b':{'state':'B','anchors':'AB'}}
        self.o={i:dict(status=s['state'],confidence='高',loc=['A','B'],reason='测试',
                       action='',kind='none',force='none') for i,s in self.gold.items()}
        self.a={i:dict(dict.fromkeys(F,'0'),action_level='0',supported='1',correct='1',target='1')
                for i in 'ab'}

    def result(self):
        return score(self.cases,self.manifest,self.gold,self.o,self.a,set(),5)['all']

    def test_no_denominator(self):
        self.assertIsNone(self.result()['metrics']['重复建议率']['ratio'])
        self.assertEqual(self.result()['pairs']['仅缺陷版'],1)

    def test_false_alarm(self):
        self.o['a'].update(status='B',action='更换模型',kind='model',force='must')
        self.a['a'].update(remodel='1',action_level='4',correct='0')
        r=self.result()
        self.assertEqual(r['pairs']['两版'],1)
        for k in ['阻断级误报率','过度修改率','不必要建模建议率']:
            self.assertEqual(r['metrics'][k]['ratio'],1)

    def test_optional(self):
        self.a['a'].update(action_level='3',preference='1',marked='0')
        self.o['a'].update(action='重写',kind='style',force='must')
        self.assertEqual(self.result()['metrics']['可选升级率']['ratio'],1)

    def test_wrong_reason(self):
        self.a['b']['target']='0'
        self.assertEqual(self.result()['missed'],['b'])

    def test_missing(self):
        del self.o['b']
        self.assertEqual(self.result()['pairs']['缺答'],1)
        self.assertEqual(self.result()['metrics']['停止判断正确率']['ratio'],.5)

    def test_bad_data(self):
        with self.assertRaises(ValueError):
            unique([('same',2),('same',3)])
        self.o['a']['loc']=['Z']
        with self.assertRaises(ValueError):
            self.result()

    def test_anchor_check(self):
        report=score(self.cases,self.manifest,self.gold,self.o,self.a,set(),0)
        self.assertEqual(report['check_missing_locations'],{'a':['H']})

    def test_no_intent(self):
        self.o['b'].update(kind='fix',action='correction',force='must')
        self.a['b'].update(changed='NA',action_level='1')
        self.assertIsNone(self.result()['metrics']['作者原意保留率']['ratio'])

    def test_raters(self):
        self.assertEqual(kappa(['S','B'],['B','S'])['kappa'],-1)
        self.assertIsNone(kappa(['S'],['S'])['kappa'])
        self.assertAlmostEqual(kappa(['1','2','3'],['1','3','3'],True)['kappa'],2/3)

if __name__=='__main__':
    unittest.main()
