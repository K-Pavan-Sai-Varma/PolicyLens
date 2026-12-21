import json
import sqlite3
from contextlib import closing
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.live_phase8 import reserve,today
from scripts.control_phase8 import manifest,OUT,contexts,catalog_from_snapshot


class ControlTests(unittest.TestCase):
    def test_control(self):
        self.assertEqual(manifest(),json.loads((OUT/"control-inputs.json").read_bytes()))
        catalog = catalog_from_snapshot()
        _,hits = next(contexts())
        ids = [h["id"] for h in hits]
        hits[0]["metadata"]["page"]=999
        self.assertNotEqual(catalog.hits(ids),hits)
        with self.assertRaises(ValueError):
            catalog.hits(ids+ids)

    def test_existing_ledger_preserved(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"ledger.db"
            day = today()
            with closing(sqlite3.connect(path)) as conn, conn:
                conn.execute("CREATE TABLE calls(day TEXT,ts REAL,provider TEXT,model TEXT)")
                conn.executemany("INSERT INTO calls VALUES (?,?,?,?)",[(day,10,"old","old")]*30)
            self.assertGreater(reserve(path,"q",20,day),0)
            self.assertEqual(reserve(path,"q",80,day),0)
            with self.assertRaises(ValueError):
                reserve(path,"q",150,day)
            for i in range(1,30):
                self.assertEqual(reserve(path,str(i),80+62*i,day),0)
            with self.assertRaises(ValueError):
                reserve(path,"extra",3000,day)
            with closing(sqlite3.connect(path)) as conn, conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM calls").fetchone()[0],60)
                self.assertEqual(conn.execute("SELECT count(*) FROM calls WHERE provider='old'").fetchone()[0],30)
    def test_headroom(self):
        from scripts.live_phase8 import valid_limits,reserve_tokens
        self.assertFalse(valid_limits({}))
        sizes = [reserve_tokens(r,h) for r,h in contexts()]
        self.assertLess(max(sizes),8000)
        self.assertLess(sum(sizes),200000)
