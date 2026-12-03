import unittest
import json
import tempfile
from pathlib import Path
from compose import boundaries, plan, write_otio, resolve_plan, composition_report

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

    def test_otio_export(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            video = root / "clip one.mov"
            audio = root / "music.wav"
            target = root / "test.otio"
            shots = [dict(file=str(video), source_in=15, frames=90, source_frames=120)]
            write_otio(target, "Test", shots, audio, 30, 300, 30, 1080, 1920)
            timeline = json.loads(target.read_text())
            self.assertEqual(timeline["OTIO_SCHEMA"], "Timeline.1")
            v, a = timeline["tracks"]["children"]
            self.assertEqual((v["kind"], a["kind"]), ("Video", "Audio"))
            picture, sound = v["children"][0], a["children"][0]
            self.assertEqual(picture["OTIO_SCHEMA"], "Clip.2")
            self.assertEqual(picture["source_range"]["start_time"]["value"], 15)
            self.assertEqual(sound["source_range"]["start_time"]["value"], 30)
            for c in (picture, sound):
                self.assertEqual(c["source_range"]["duration"]["value"], 90)
                self.assertEqual(c["source_range"]["duration"]["rate"], 30)
            ref = picture["media_references"][picture["active_media_reference_key"]]
            self.assertEqual(ref["target_url"], video.resolve().as_uri())
            self.assertEqual(ref["available_range"]["duration"]["value"], 120)

    def test_duration_modes(self):
        assets=[dict(file=str(i), duration=4, captured=str(i)) for i in range(3)]
        options=dict(duration='music', cuts=dict(interval=3))
        cuts, shots=resolve_plan(assets, 250, 30, 30, options)
        self.assertEqual(cuts, [0,90,180,220])
        self.assertEqual(sum(s['frames'] for s in shots),220)
        with self.assertRaises(ValueError):
            resolve_plan(assets, 600, 0, 30, options)
        options['duration']='media'
        cuts, shots=resolve_plan(assets,600,0,30,options)
        self.assertEqual(cuts,[0,90,180,270])
        self.assertEqual(len(shots),3)

    def test_report(self):
        assets=[dict(file='a',duration=4),dict(file='b',duration=1),dict(file='c',duration=8)]
        shots=[dict(file='a',frames=90)]
        report=composition_report(assets,assets[:2],shots,[0,90],300,30,30)
        self.assertEqual(report['media']['source_seconds'],13)
        self.assertEqual(report['media']['picture_seconds'],3)
        self.assertEqual(report['music']['unused_after_start_seconds'],6)
        self.assertEqual([d['reason'] for d in report['media']['dropped']],['too_short','orientation'])

    def test_variable_slots_chronological(self):
        assets=[dict(file='a',duration=1,captured='1'),dict(file='b',duration=3,captured='2')]
        shots=plan(assets,[0,30,120],30,dict(seed=42))
        self.assertEqual([s['file'] for s in shots],['a','b'])
