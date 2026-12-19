import unittest
from pathlib import Path
from scripts.check import review

sample = Path(__file__).with_name("example.headers").read_text()


def pending(data, sensitive=False):
    return [r["control"] for r in review(data, sensitive) if r["status"] == "review"]


class Checks(unittest.TestCase):
    def test_example(self):
        self.assertEqual(pending(sample.replace("\n", "\r\n")), [])

    def test_private(self):
        self.assertEqual(pending(sample, True), ["Sensitive response storage"])
        self.assertFalse(pending(sample + "Cache-Control: private, no-store", True))

    def test_api(self):
        self.assertEqual(len(review("HTTP/1.1 200 OK\nContent-Type: application/json")), 2)

    def test_report_only(self):
        self.assertEqual(len(pending(sample.replace("Policy: default", "Policy-Report-Only: default"))), 2)

    def test_cookies(self):
        data = sample + "Set-Cookie: private=secret; SameSite=None"
        self.assertEqual(len(pending(data)), 3)
        self.assertNotIn("secret", str(review(data)))

    def test_disabled(self):
        self.assertEqual(pending(sample.replace("86400", "0")), ["HSTS positive lifetime"])

    def test_invalid(self):
        for data in ("", sample + "\nbody", sample + sample, sample.replace("200", "302")):
            with self.assertRaises(ValueError):
                review(data)
