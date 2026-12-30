"""Disconnected guests must not mint multiple victory receipts."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("pair",ROOT/"Tools/pair.py")
pair=importlib.util.module_from_spec(spec)
spec.loader.exec_module(pair)

class PairChecks(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store=Path(tmp.name)
        self.views={}
        for side in ("host","guest"):
            transcript=(ROOT/"tests/fixtures/pair"/f"raid-{side}.txt").read_text()
            file=self.store/f"raid-{side}.log"
            file.write_text(transcript)
            self.views[side]=file
    def test_recovery(self):
        pair.check(self.store)
    def test_missing_disconnect(self):
        guest=self.views["guest"]
        guest.write_text(guest.read_text().replace("RAID_INTERRUPT","UNEXPECTED"))
        with self.assertRaises(ValueError):pair.check(self.store)
    def test_duplicate_grant(self):
        guest=self.views["guest"]
        guest.write_text(guest.read_text().replace("awards=1","awards=2"))
        with self.assertRaises(ValueError):pair.check(self.store)
    def test_mixed_voyages(self):
        host=self.views["host"]
        host.write_text(host.read_text().replace("voyage=","voyage=other"))
        with self.assertRaises(ValueError):pair.check(self.store)
if __name__=="__main__":unittest.main()
