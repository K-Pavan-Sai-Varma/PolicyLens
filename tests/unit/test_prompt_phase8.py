import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.prompt_phase8 import reserve,today,verify_inputs,PROMPT,generation


class PromptBudget(unittest.TestCase):
    def test_guard(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)/"local.sqlite"
            with closing(sqlite3.connect(p)) as db,db:
                db.execute("CREATE TABLE calls(day TEXT,ts REAL,provider TEXT,model TEXT)")
                db.executemany("INSERT INTO calls VALUES (?,?,?,?)",[(today(),1,"old","old")]*60)
            reserve(p,today(),"1",100)
            with self.assertRaises(ValueError):
                reserve(p,today(),"2",110)
            with self.assertRaises(ValueError):
                reserve(p,today(),"1",200)
            for i in range(2,31):
                reserve(p,today(),str(i),100*i)
            with self.assertRaises(ValueError):
                reserve(p,today(),"extra",5000)
            with closing(sqlite3.connect(p)) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM calls").fetchone()[0],90)

    def test_inputs(self):
        self.assertTrue(PROMPT.startswith(generation.PROMPT))
        self.assertNotIn("DEV-",PROMPT)
        self.assertEqual(len(verify_inputs()["records"]),30)
