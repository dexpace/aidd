import io
import unittest
from datetime import datetime

from prices.importer import import_prices, next_import
from prices.model import Settings, State


class Fake:
    def __init__(self, text):
        self.file, self.rows, self.did = io.StringIO(text), [], []

    def open(self, url):
        return self.file

    def begin(self):
        return self

    def insert(self, price):
        self.rows.append(price)

    def commit(self):
        self.did.append("commit")

    def rollback(self):
        self.did.append("rollback")


class ImportTest(unittest.TestCase):
    settings = Settings("acme", "sftp://u:p@h/prices.csv", 60)

    def test_imports_a_state_it_has_no_name_for(self):
        fake = Fake("a,5,new\n")
        import_prices(self.settings, fake, fake)
        self.assertEqual(([p.state for p in fake.rows], fake.did), ([State.OTHER], ["commit"]))

    def test_a_bad_line_rolls_back(self):
        fake = Fake("a,5,active\nb,x,active\n")
        with self.assertRaises(ValueError):
            import_prices(self.settings, fake, fake)
        self.assertEqual((fake.did, fake.file.closed), (["rollback"], True))

    def test_next_import(self):
        last = datetime(2026, 1, 1)
        self.assertEqual(next_import(self.settings, last), datetime(2026, 1, 1, 0, 1))
        with self.assertRaises(ValueError):
            next_import(Settings("acme", "", -1), last)


if __name__ == "__main__":
    unittest.main()
