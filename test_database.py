import unittest
import subprocess
import sys
import tempfile
from pathlib import Path

PROGRAM = Path(__file__).resolve().with_name("database.py")


class TestDatabase(unittest.TestCase):

    def run_commands(self, commands):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [sys.executable, str(PROGRAM)],
                input=commands + "\nEXIT\n",
                text=True,
                capture_output=True,
                cwd=folder,
                check=True
            )
            return result.stdout.splitlines()

    # Test storing and getting a value
    def test_set_get(self):
        result = self.run_commands("SET color blue\nGET color")
        self.assertEqual(result, ["OK", "blue"])

    # Test updating a value
    def test_update(self):
        result = self.run_commands("SET a 1\nSET a 2\nGET a")
        self.assertEqual(result, ["OK", "OK", "2"])

    # Test a missing key
    def test_missing_key(self):
        result = self.run_commands("GET missing")
        self.assertEqual(result, [""])

    # Test deleting a key
    def test_delete(self):
        result = self.run_commands("SET a 1\nDEL a\nEXISTS a")
        self.assertEqual(result, ["OK", "1", "0"])

    # Test increasing and decreasing a number
    def test_numbers(self):
        result = self.run_commands("SET count 0\nINCR count\nDECR count")
        self.assertEqual(result, ["OK", "1", "0"])


if __name__ == "__main__":
    unittest.main()
