"""Get the dataset: download if needed, join the image parts, check, unzip.

Either put the 6 files of the data-v1 release in data/raw/ yourself, or set
GH_TOKEN (a GitHub token that can read this repo) and the script downloads them.
    python data/get_data.py
"""
import csv
import hashlib
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

REPO = "BasileDidierjean/Promptable-Segmentation-for-Expert-in-the-Loop-Annotation-of-Oral-Lesions"

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
CHUNK = 1 << 22


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(CHUNK):
            h.update(block)
    return h.hexdigest()


def download(names):
    """Download the missing files of the release. Needs GH_TOKEN because the repo is private."""
    def get(url, accept):
        req = Request(url, headers={"Accept": accept})
        # "unredirected": the token goes to GitHub only, not to the storage server behind it
        req.add_unredirected_header("Authorization", f"Bearer {os.environ['GH_TOKEN']}")
        return urlopen(req)

    try:
        with get(f"https://api.github.com/repos/{REPO}/releases/tags/data-v1", "application/json") as r:
            urls = {a["name"]: a["url"] for a in json.load(r)["assets"]}
    except HTTPError as e:
        sys.exit(f"GitHub said {e.code}: the token in GH_TOKEN can't read this repo. "
                 "Make a classic token with the 'repo' box ticked, and check you were added to the repo.")
    RAW.mkdir(parents=True, exist_ok=True)
    for name in names:
        print("downloading", name)
        tmp = RAW / (name + ".tmp")
        with get(urls[name], "application/octet-stream") as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f, CHUNK)
        tmp.rename(RAW / name)


def main():
    images, archive = RAW / "Images", RAW / "Images.zip"
    parts = [RAW / f"Images.zip.{i}.part" for i in range(3)]
    done = images.is_dir() and len(list(images.glob("*.jpg"))) == 3000

    if os.environ.get("GH_TOKEN"):
        wanted = ["Annotation.json", "Imagewise_Data.csv", "Patientwise_Data.csv"]
        if not done and not archive.exists():
            wanted += [p.name for p in parts]
        wanted = [n for n in wanted if not (RAW / n).exists()]
        if wanted:
            download(wanted)

    if not done and not archive.exists():
        missing = [p.name for p in parts if not p.exists()]
        if missing:
            sys.exit(f"missing in data/raw: {', '.join(missing)}")
        print("joining the 3 parts...")
        with open(archive, "wb") as out:
            for p in parts:
                with open(p, "rb") as f:
                    while block := f.read(CHUNK):
                        out.write(block)

    for line in (HERE / "checksums.txt").read_text().splitlines():
        expected, name = line.split()
        if name == "Images.zip" and done:
            continue
        path = RAW / name
        if not path.exists():
            sys.exit(f"missing in data/raw: {name}")
        if sha256(path) != expected:
            sys.exit(f"{name} is broken, delete it and download again")
        print("ok", name)

    if not done:
        print("unzipping...")
        with zipfile.ZipFile(archive) as z:
            z.extractall(RAW)

    n_images = len(list(images.glob("*.jpg")))
    with open(RAW / "Imagewise_Data.csv", encoding="utf-8-sig") as f:
        n_rows = len(list(csv.DictReader(f)))
    with open(RAW / "Patientwise_Data.csv", encoding="utf-8-sig") as f:
        n_patients = len(list(csv.DictReader(f)))
    if (n_images, n_rows, n_patients) != (3000, 3000, 714):
        sys.exit(f"wrong counts: {n_images} photos, {n_rows} rows, {n_patients} patients")

    # everything is checked and unzipped, so the big files are not needed anymore
    for p in [archive, *parts]:
        p.unlink(missing_ok=True)
    print("all good: 3000 photos, 714 patients")


if __name__ == "__main__":
    main()
