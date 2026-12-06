from datetime import date
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from countdown import SettingsStore, days_remaining, database_path, parse_date


class CountdownTests(unittest.TestCase):
    def test_days(self):
        today = date(2027, 6, 1)
        self.assertEqual(days_remaining(date(2027, 6, 25), today), 24)
        self.assertEqual(days_remaining(today, today), 0)
        self.assertEqual(days_remaining(date(2027, 5, 31), today), 0)

    def test_validation(self):
        self.assertEqual(parse_date("2028-02-29"), date(2028, 2, 29))
        for value in ("2027-02-29", "2027-06-31", "2027/06/25", "2027-6-25"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_date(value)

    def test_empty_database_and_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "中文目录" / "settings.sqlite3"
            store = SettingsStore(path)
            self.assertEqual(store.load(), {"中考": None, "二诊": None})
            dates = {"中考": date(2027, 6, 20), "二诊": date(2027, 4, 10)}
            store.save(dates)
            store.close()
            reopened = SettingsStore(path)
            try:
                self.assertEqual(reopened.load(), dates)
                reopened.save({"中考": None, "二诊": dates["二诊"]})
                self.assertEqual(reopened.load(), {"中考": None, "二诊": dates["二诊"]})
                reopened.connection.execute("UPDATE exams SET exam_date = '2027-04-15' WHERE name = '二诊'")
                self.assertEqual(reopened.load()["二诊"], date(2027, 4, 15))
            finally:
                reopened.close()

    def test_legacy_migration(self):
        for configured in (0, 1):
            with self.subTest(configured=configured), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "old.sqlite3"
                with sqlite3.connect(path) as conn:
                    conn.execute("CREATE TABLE settings (id INTEGER PRIMARY KEY, exam_time TEXT, configured INTEGER)")
                    conn.execute("INSERT INTO settings VALUES (1, '2027-06-20 09:00:00', ?)", (configured,))
                store = SettingsStore(path)
                self.assertEqual(store.load(), {"中考": date(2027, 6, 20) if configured else None, "二诊": None})
                store.save({"中考": None, "二诊": None})
                store.close()
                store = SettingsStore(path)
                self.assertEqual(store.load(), {"中考": None, "二诊": None})
                store.close()

    def test_database_beside_script(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "中文目录" / "countdown.py"
            with patch("countdown.__file__", str(script)), patch("countdown.sys.frozen", False, create=True):
                self.assertEqual(database_path(), script.resolve().parent / "countdown.sqlite3")

    def test_database_beside_exe_not_extraction_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            executable = Path(folder) / "中文目录" / "countdown.exe"
            with patch("countdown.sys.frozen", True, create=True), patch("countdown.sys.executable", str(executable)), patch("countdown.__file__", str(Path(folder) / "_MEI123" / "countdown.py")):
                self.assertEqual(database_path(), executable.resolve().parent / "countdown.sqlite3")


if __name__ == "__main__":
    unittest.main()
