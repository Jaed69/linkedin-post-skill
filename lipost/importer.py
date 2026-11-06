"""Read the user's own LinkedIn data export into a private profile.json.

Only an allowlist of export files is opened; messages, connections, invitations and
every other file are never read. Private columns are dropped from the files read.
"""

import csv
import io
import json
import os
import posixpath
import zipfile

KNOWN_FILES = (
    "Profile.csv", "Positions.csv", "Education.csv", "Skills.csv", "Shares.csv",
    "Certifications.csv", "Projects.csv", "Honors.csv", "Languages.csv", "Courses.csv",
    "Recommendations_Received.csv",
)
PRIVATE_COLUMNS = frozenset({
    "Address", "Birth Date", "Zip Code", "Maiden Name", "Instant Messengers",
    "Email Address", "Email Addresses", "Phone Number", "Phone Numbers",
})


class ExportError(Exception):
    """A usage error while importing (exit code 2)."""


def data_dir(env):
    base = env.get("XDG_DATA_HOME") or os.path.join(env.get("HOME", "~"), ".local", "share")
    return os.path.join(os.path.expanduser(base), "lipost")


def profile_path(env):
    return os.path.join(data_dir(env), "profile.json")


def section_name(filename):
    return filename[:-len(".csv")].lower()


def _read_zip(path):
    try:
        zf = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        raise ExportError(f"{path} is not a zip file or a folder") from None
    found = {}
    with zf:
        for info in zf.infolist():
            name = info.filename
            parts = name.replace("\\", "/").split("/")
            if name.startswith(("/", "\\")) or ".." in parts:
                raise ExportError(f"unsafe path in archive: {name!r}; nothing imported")
            base = posixpath.basename(name.replace("\\", "/"))
            if base in KNOWN_FILES and base not in found:
                found[base] = zf.read(info).decode("utf-8-sig")
    return found


def _read_dir(path):
    found = {}
    for root, dirs, files in os.walk(path):
        dirs.sort()
        for name in sorted(files):
            full = os.path.join(root, name)
            if name in KNOWN_FILES and name not in found and not os.path.islink(full):
                with open(full, encoding="utf-8-sig") as fh:
                    found[name] = fh.read()
    return found


def _strip_notes(text):
    """Drop a leading `Notes:` block, which ends at the first blank line."""
    if not text.lstrip().startswith("Notes:"):
        return text
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if not line.strip():
            return "".join(lines[i + 1:])
    return ""


def parse_csv(text):
    rows = []
    for row in csv.DictReader(io.StringIO(_strip_notes(text))):
        clean = {k.strip(): (v or "").strip() for k, v in row.items()
                 if k is not None and k.strip() not in PRIVATE_COLUMNS}
        if any(clean.values()):
            rows.append(clean)
    return rows


def read_export(path):
    """Return ({section: rows}, [missing files]) for a zip or an extracted folder."""
    if os.path.isdir(path):
        found = _read_dir(path)
    elif os.path.isfile(path):
        found = _read_zip(path)
    else:
        raise ExportError(f"{path} does not exist")
    if not found:
        raise ExportError(f"no LinkedIn export files found in {path}; "
                           f"expected some of: {', '.join(KNOWN_FILES)}")
    sections = {section_name(name): parse_csv(text) for name, text in found.items()}
    missing = [name for name in KNOWN_FILES if name not in found]
    return sections, missing


def write_private_json(path, data):
    folder = os.path.dirname(path)
    os.makedirs(folder, mode=0o700, exist_ok=True)
    os.chmod(folder, 0o700)
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def post_date_range(shares):
    dates = sorted(row["Date"][:10] for row in shares if row.get("Date"))
    return (dates[0], dates[-1]) if dates else None
