"""Download only the 10 required PlantVillage classes (about 200 MB).

The complete repository is about 2 GB. Git's "sparse checkout" downloads just
the folders we ask for. Git must be installed: https://git-scm.com

Run:  python ml/download_dataset.py
"""
import subprocess
import sys
from pathlib import Path

from classes import CLASS_NAMES

REPOSITORY = "https://github.com/spMohanty/PlantVillage-Dataset"
# A fixed version, so everyone who runs this gets the same images.
COMMIT = "7f7ecc7e1eaca78107e3affe7cb5abd9427e139a"

TARGET = Path(__file__).resolve().parent / "dataset" / "PlantVillage-Dataset"


def git(*arguments, **options):
    subprocess.run(["git", "-C", str(TARGET), *arguments], check=True, **options)


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    if not (TARGET / ".git").exists():
        git("init", "--quiet")
        git("remote", "add", "origin", REPOSITORY)

    # Lines starting with "/" are paths inside the repository.
    wanted = ["/leaf-map.json"] + [f"/raw/color/{name}/" for name in CLASS_NAMES]
    git("sparse-checkout", "set", "--no-cone", "--stdin", input="\n".join(wanted), text=True)

    print("Downloading. This can take several minutes...", flush=True)
    # blob:none = get the file list first, then only the images we need.
    git("fetch", "--depth=1", "--filter=blob:none", "origin", COMMIT)
    git("checkout", "--quiet", "FETCH_HEAD")

    for name in CLASS_NAMES:
        count = sum(1 for _ in (TARGET / "raw" / "color" / name).iterdir())
        print(f"{name:32} {count:5} images")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        sys.exit(f"Git or a dataset folder was not found: {error}")
    except subprocess.CalledProcessError:
        sys.exit("The download failed. Check your internet connection and run this again.")
