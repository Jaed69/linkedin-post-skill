"""`lipost import`: read the user's own LinkedIn data export into a private profile.json."""

import hashlib
import json
import os
import stat
import unittest
import zipfile

from helpers import CliTestCase

PROFILE_CSV = (
    "First Name,Last Name,Maiden Name,Address,Birth Date,Headline,Summary,Industry,"
    "Zip Code,Geo Location,Twitter Handles,Websites,Instant Messengers\n"
    'Ana,Quispe,,Av. Siempre Viva 742,1999-01-01,Junior developer,"Construyo cosas.\n\nY aprendo.",'
    "Software,15001,Lima,,[https://ana.dev],[skype:ana]\n"
)
POSITIONS_CSV = (
    "Company Name,Title,Description,Location,Started On,Finished On\n"
    "Acme,Intern,Built dashboards,Lima,Jan 2025,Jun 2025\n"
)
SHARES_CSV = (
    "Date,ShareLink,ShareCommentary,SharedUrl,MediaUrl,Visibility\n"
    '2026-10-31 12:00:00,https://www.linkedin.com/feed/update/1,"No ganamos.\n\nPero aprendimos.",,,MEMBER_NETWORK\n'
    '2025-03-02 09:30:00,https://www.linkedin.com/feed/update/2,Primer post,,,MEMBER_NETWORK\n'
)
SKILLS_CSV = "Notes:\n\"This file lists your skills.\"\n\nName\nPython\nSQL\n"
CONNECTIONS_CSV = (
    "Notes:\n\"Connections\"\n\nFirst Name,Last Name,Email Address,Company,Position\n"
    "Luis,Rojas,luis@example.com,Beta,Dev\n"
)
MESSAGES_CSV = "FROM,TO,CONTENT\nLuis,Ana,secreto\n"

EXPORT_FILES = {
    "Profile.csv": PROFILE_CSV,
    "Positions.csv": POSITIONS_CSV,
    "Shares.csv": SHARES_CSV,
    "Skills.csv": SKILLS_CSV,
    "Connections.csv": CONNECTIONS_CSV,
    "messages.csv": MESSAGES_CSV,
}


def sha256_tree(path):
    h = hashlib.sha256()
    if os.path.isfile(path):
        with open(path, "rb") as fh:
            h.update(fh.read())
        return h.hexdigest()
    for root, _, files in sorted(os.walk(path)):
        for name in sorted(files):
            with open(os.path.join(root, name), "rb") as fh:
                h.update(name.encode() + fh.read())
    return h.hexdigest()


class ImportTest(CliTestCase):
    use_server = False

    def make_zip(self, files=None, name="export.zip"):
        path = self.path(name)
        with zipfile.ZipFile(path, "w") as zf:
            for member, content in (files or EXPORT_FILES).items():
                zf.writestr(member, content)
        return path

    def make_dir(self, files=None):
        path = self.path("export-dir")
        os.makedirs(path)
        for member, content in (files or EXPORT_FILES).items():
            with open(os.path.join(path, member), "w", encoding="utf-8") as fh:
                fh.write(content)
        return path

    def profile_path(self):
        return os.path.join(self.tmp, "data", "lipost", "profile.json")

    def run_import(self, source):
        self.env["XDG_DATA_HOME"] = os.path.join(self.tmp, "data")
        return self.run_cli("import", source)

    def read_raw(self):
        with open(self.profile_path(), encoding="utf-8") as fh:
            return fh.read()

    def load_profile(self):
        with open(self.profile_path(), encoding="utf-8") as fh:
            return json.load(fh)

    def assert_imported(self, proc):
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.load_profile()
        profile = data["profile"][0]
        self.assertEqual(profile["Headline"], "Junior developer")
        self.assertEqual(profile["Summary"], "Construyo cosas.\n\nY aprendo.")
        self.assertEqual(profile["Geo Location"], "Lima")
        self.assertEqual(data["positions"][0]["Title"], "Intern")
        self.assertEqual([s["Name"] for s in data["skills"]], ["Python", "SQL"])
        self.assertEqual(data["shares"][0]["ShareCommentary"], "No ganamos.\n\nPero aprendimos.")
        return data

    def test_import_zip_writes_profile_json(self):
        proc = self.run_import(self.make_zip())
        self.assert_imported(proc)
        self.assertIn(self.profile_path(), proc.stdout)

    def test_import_extracted_folder(self):
        self.assert_imported(self.run_import(self.make_dir()))

    def test_private_columns_are_dropped(self):
        self.run_import(self.make_zip())
        profile = self.load_profile()["profile"][0]
        for column in ("Address", "Birth Date", "Zip Code", "Maiden Name", "Instant Messengers"):
            self.assertNotIn(column, profile)
        raw = self.read_raw()
        for secret in ("Siempre Viva", "1999-01-01", "15001", "skype:ana"):
            self.assertNotIn(secret, raw)

    def test_connections_and_messages_are_never_read(self):
        self.run_import(self.make_zip())
        raw = self.read_raw()
        for secret in ("luis@example.com", "Rojas", "secreto"):
            self.assertNotIn(secret, raw)
        self.assertNotIn("connections", self.load_profile())

    def test_output_is_private(self):
        self.run_import(self.make_zip())
        self.assertEqual(stat.S_IMODE(os.stat(self.profile_path()).st_mode), 0o600)
        folder = os.path.dirname(self.profile_path())
        self.assertEqual(stat.S_IMODE(os.stat(folder).st_mode), 0o700)

    def test_export_is_not_modified(self):
        for source in (self.make_zip(), self.make_dir()):
            before = sha256_tree(source)
            self.run_import(source)
            self.assertEqual(sha256_tree(source), before)

    def test_summary_reports_counts_date_range_and_missing_files(self):
        proc = self.run_import(self.make_zip())
        self.assertIn("Posts: 2 (2025-03-02 to 2026-10-31)", proc.stdout)
        self.assertIn("Skills: 2", proc.stdout)
        self.assertIn("Not in export:", proc.stdout)
        self.assertIn("Education.csv", proc.stdout)

    def test_refuses_path_that_is_not_zip_or_folder(self):
        proc = self.run_import(self.write_text("hello", name="notes.txt"))
        self.assertEqual(proc.returncode, 2)
        self.assertFalse(os.path.exists(self.profile_path()))

    def test_refuses_zip_without_known_files(self):
        proc = self.run_import(self.make_zip({"messages.csv": MESSAGES_CSV}))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("no LinkedIn export files", proc.stderr)
        self.assertFalse(os.path.exists(self.profile_path()))

    def test_refuses_zip_member_escaping_archive(self):
        proc = self.run_import(self.make_zip({"../Profile.csv": PROFILE_CSV}))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("unsafe", proc.stderr)
        self.assertFalse(os.path.exists(self.profile_path()))

    def test_import_help_names_sources(self):
        proc = self.run_cli("import", "--help")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("Get a copy of your data", proc.stdout)


if __name__ == "__main__":
    unittest.main()
