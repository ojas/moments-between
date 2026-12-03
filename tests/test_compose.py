import unittest
from compose import boundaries, plan

class ComposerTests(unittest.TestCase):
    def test_default(self):
        self.assertEqual(boundaries(60,30,3),list(range(0,1801,90)))
    def test_cues(self):
        self.assertEqual(boundaries(6,30,3,cues=[10,13,16],music_start=10),[0,90,180])
    def test_selection(self):
        assets=[dict(file=str(i),duration=4,captured=f'{i:02}') for i in range(30)]
        cuts=boundaries(60,30,3)
        a=plan(assets,cuts,30,{'seed':42})
        self.assertEqual(a,plan(assets,cuts,30,{'seed':42}))
        self.assertEqual(len({s['file'] for s in a}),20)
        self.assertEqual(sum(s['frames'] for s in a),1800)
        self.assertTrue(all(s['source_in']==15 for s in a))
    def test_insufficient(self):
        with self.assertRaises(ValueError): plan([], [0,90],30,{})
