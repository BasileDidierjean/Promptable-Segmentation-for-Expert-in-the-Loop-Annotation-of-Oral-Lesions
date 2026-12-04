"""Join the image parts, check the files and unzip the photos.

Put the 6 files of the data-v1 release in data/raw/ first, then run:
    python data/get_data.py
"""
import csv
import hashlib
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
CHUNK = 1 << 22


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(CHUNK):
            h.update(block)
    return h.hexdigest()


def main():
    images, archive = RAW / "Images", RAW / "Images.zip"
    parts = [RAW / f"Images.zip.{i}.part" for i in range(3)]
    done = images.is_dir() and len(list(images.glob("*.jpg"))) == 3000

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
