import json
import tempfile
import unittest
from pathlib import Path
from analyze import group_beats, describe, main
from compose import boundaries


class BeatTests(unittest.TestCase):
    def test_group_phase_and_offset(self):
        beats=[i*.75 for i in range(12)]
        self.assertEqual(group_beats(beats,9),[0,3,6])
        self.assertEqual(group_beats(beats,9,4,1,.1),[.85,3.85,6.85])
        self.assertEqual(group_beats(beats,9,4,0,-.1),[2.9,5.9])

    def test_validation(self):
        for beats in ([0], [0,0], [0,9], [0,float("nan")]):
            with self.assertRaises(ValueError):
                group_beats(beats,9)
        with self.assertRaises(ValueError):
            group_beats([0,1],9,4,4)
        with self.assertRaises(ValueError):
            group_beats([0,1],9,4,0,100)

    def test_diagnostics(self):
        d=describe([0,.75,1.5,2.25],3,80)
        self.assertEqual(d["median_interval_bpm"],80)
        self.assertEqual(d["warnings"],[])

    def test_compose_excerpt(self):
        cues=group_beats([i*.75 for i in range(12)],9)
        self.assertEqual(boundaries(5,30,3,cues=cues,music_start=2),[0,30,120,150])

    def test_regroup_and_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            prefix=Path(directory)/"track"
            path=Path(str(prefix)+".beats.json")
            beats=[i*.75 for i in range(12)]
            result=dict(beats=beats,duration_seconds=9,diagnostics=describe(beats,9,80))
            original=json.dumps(result)
            path.write_text(original)
            args=["--from-beats",str(path),"--phase","1"]
            self.assertEqual(main(args),0)
            cues=Path(str(prefix)+".cues.json")
            self.assertEqual(json.loads(cues.read_text()),[.75,3.75,6.75])
            with self.assertRaises(SystemExit):
                main(args)
            self.assertEqual(path.read_text(),original)
