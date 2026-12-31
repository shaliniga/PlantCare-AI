"""Download the photos used to train and test the leaf check (about 200 MB).

Run:  python ml/download_leaf_check.py

leaf_check_images.csv lists every photo, so everyone gets the same ones:
  object          things such as chairs and animals (Caltech-101)
  other_plant     leaves of plants we do not support (PlantVillage)
  garden_leaf     supported plants photographed outdoors (PlantDoc)
  everyday_photo  ordinary photos, used only for testing (COCO, Lorem Picsum)
"""
import csv
import io
import socket
import tarfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent
LIST_FILE = ML_DIR / "leaf_check_images.csv"
FOLDER = ML_DIR / "dataset" / "leaf_check"
CALTECH_URL = "https://data.caltech.edu/records/mzrjq-6wc02/files/caltech-101.zip?download=1"


def read_list():
    """Return the listed photos, each with the path where it is stored."""
    with LIST_FILE.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for number, row in enumerate(rows):
        row["path"] = FOLDER / row["group"] / f"{number:04}.jpg"
    return rows


_find_addresses = socket.getaddrinfo


def find_addresses_ipv4_first(*args, **kwargs):
    # On networks with broken IPv6, Python waits a long time before it tries
    # IPv4. Trying IPv4 first avoids this.
    return sorted(_find_addresses(*args, **kwargs),
                  key=lambda address: address[0] != socket.AF_INET)


socket.getaddrinfo = find_addresses_ipv4_first


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "python"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def save(path, data):
    # Write to a temporary name first, so a stopped download leaves no half file.
    part = path.with_suffix(".part")
    part.write_bytes(data)
    part.replace(path)


def download_photo(row):
    """Download one photo. Return False if that is not possible."""
    for _attempt in range(3):
        try:
            save(row["path"], fetch(row["source"]))
            return True
        except OSError:  # includes network errors
            continue
    return False


def download_caltech(rows):
    """Caltech-101 is one large archive. Save only the listed photos from it."""
    wanted = {row["source"].removeprefix("caltech:"): row["path"] for row in rows}
    with zipfile.ZipFile(io.BytesIO(fetch(CALTECH_URL))) as archive:
        inner = archive.open("caltech-101/101_ObjectCategories.tar.gz")
        with tarfile.open(fileobj=inner, mode="r|gz") as photos:
            for member in photos:
                name = member.name.removeprefix("101_ObjectCategories/")
                if name in wanted:
                    save(wanted[name], photos.extractfile(member).read())


def main():
    rows = read_list()
    for row in rows:
        row["path"].parent.mkdir(parents=True, exist_ok=True)
    missing = [row for row in rows if not row["path"].exists()]
    print(f"{len(rows)} photos listed, {len(missing)} to download")

    caltech = [row for row in missing if row["source"].startswith("caltech:")]
    single = [row for row in missing if not row["source"].startswith("caltech:")]
    with ThreadPoolExecutor(12) as pool:
        big = pool.submit(download_caltech, caltech) if caltech else None
        list(pool.map(download_photo, single))
        if big:
            big.result()

    missing = [row for row in rows if not row["path"].exists()]
    if missing:
        raise SystemExit(f"{len(missing)} photos are missing. Run this command again.")
    print("Finished.")


if __name__ == "__main__":
    main()
