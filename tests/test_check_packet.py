import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT / "journal-submission" / "scripts" / "check_packet.py"


class PacketChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.demo_dir = Path(self.temp.name) / "demo"
        shutil.copytree(PROJECT / "demo", self.demo_dir)

    def run_check(self, observation):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.demo_dir / "packet.json"),
             str(self.demo_dir / observation)],
            capture_output=True, text=True, check=False,
        )

    def test_ready_draft(self):
        proc = self.run_check("observed-ready.json")
        self.assertEqual(0, proc.returncode, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertTrue(report["passed"])
        self.assertEqual(19, report["comparisons"])
        self.assertEqual("Draft — preview checked; awaiting author",
                         report["portal_status_as_recorded"])

    def test_finds_all_five_discrepancies(self):
        proc = self.run_check("observed-with-errors.json")
        self.assertEqual(1, proc.returncode, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertFalse(report["passed"])
        self.assertEqual({
            "disclosure.conflict_of_interest": "not_observed",
            "portal.authors": "mismatch",
            "portal.correspondence_email": "mismatch",
            "portal.funding": "mismatch",
            "portal_files": "upload_order_name_or_role",
        }, {issue["location"]: issue["issue"] for issue in report["findings"]})

    def test_boolean_field_does_not_match_a_number(self):
        path = self.demo_dir / "observed-ready.json"
        contents = json.loads(path.read_text(encoding="utf-8"))
        contents["surfaces"]["portal"]["authors"][0]["corresponding"] = 0
        path.write_text(json.dumps(contents), encoding="utf-8")
        proc = self.run_check("observed-ready.json")
        self.assertEqual(1, proc.returncode, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(["portal.authors"], [x["location"] for x in report["findings"]])

    def test_absolute_paths_are_invalid_in_portable_manifests(self):
        packet = self.demo_dir / "packet.json"
        contents = json.loads(packet.read_text(encoding="utf-8"))
        contents["files"][0]["path"] = "R:/outside.txt"
        packet.write_text(json.dumps(contents), encoding="utf-8")
        proc = self.run_check("observed-ready.json")
        self.assertEqual(2, proc.returncode)
        self.assertIn("stay inside", proc.stderr)

    def test_same_name_but_stale_file(self):
        path = self.demo_dir / "files" / "manuscript.txt"
        path.write_bytes(path.read_bytes() + b"\nold attachment\n")
        proc = self.run_check("observed-ready.json")
        self.assertEqual(1, proc.returncode, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(["file_changed"], [x["issue"] for x in report["findings"]])

    def test_file_path_cannot_escape_packet(self):
        packet = self.demo_dir / "packet.json"
        contents = json.loads(packet.read_text(encoding="utf-8"))
        contents["files"][0]["path"] = "../private.docx"
        packet.write_text(json.dumps(contents), encoding="utf-8")
        proc = self.run_check("observed-ready.json")
        self.assertEqual(2, proc.returncode, proc.stderr)
        self.assertIn("stay inside", proc.stderr)


if __name__ == "__main__":
    unittest.main()
