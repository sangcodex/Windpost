"""Negative and positive cases for independent player log validation."""
from pathlib import Path
import importlib.util
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("receipts",ROOT/"Tools/receipts.py")
receipts=importlib.util.module_from_spec(spec)
spec.loader.exec_module(receipts)

class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.logs={name:line+"\nPROOF_END errors=0 frames=142\n" for name,line in receipts.TRIALS.items()}
        for trial in ['atlas-day','atlas-reload','atlas-post','atlas-letter','atlas-rail','atlas-return']:
            prefix='first=' if trial=='atlas-day' else 'avatar='
            self.logs[trial]+='ARCHIVE_TEST '+prefix+'abc\n'
        self.logs['atlas-day']+='SNAP gate fps=30\nWINDPOST Unity 6 store=/Users/Example\n'
        self.logs['atlas-measure']+='ATLAS_METER tag=lake fps=77.64 p95=22\n'
        for trial in ['raid-host','raid-guest']:
            self.logs[trial]=self.logs[trial].replace('\nPROOF_END',' voyage=321 gates=4 frame=811 packets=68 rejoin=1 awards=1 receipts=1\nPROOF_END')
        self.logs['raid-guest']+='RAID_INTERRUPT role=guest frame=201\n'

    def test_private_path_and_capture_framerate_removed(self):
        lines=receipts.validate(self.logs)
        self.assertNotIn('/Users/',str(lines))
        self.assertNotIn('fps=30',str(lines['atlas-day']))
        self.assertIn('fps=77.64',str(lines['atlas-measure']))

    def test_denies_swapped_reload(self):
        self.logs['atlas-return']=self.logs['atlas-return'].replace('abc','xyz')
        with self.assertRaises(ValueError):receipts.validate(self.logs)

    def test_denies_wrong_settlement(self):
        self.logs['raid-guest']=self.logs['raid-guest'].replace('frame=811','frame=812')
        with self.assertRaises(ValueError):receipts.validate(self.logs)

    def test_denies_partial_restart(self):
        self.logs['atlas-tide']+='PROOF_END errors=0 frames=0\n'
        with self.assertRaises(ValueError):receipts.validate(self.logs)

    def test_denies_engine_failure(self):
        self.logs['atlas-rain']+='InvalidOperationException: Missing bird\n'
        with self.assertRaises(ValueError):receipts.validate(self.logs)

if __name__=='__main__':
    unittest.main()
