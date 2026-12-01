"""Download and verify the fixed Day 1 snapshot without changing its contents."""

import hashlib
import json
from pathlib import Path
import shutil
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]


def verify(path: Path, source: dict) -> None:
    """Check the file against the size and SHA-256 published by Hugging Face."""
    with path.open("rb") as raw_file:
        checksum = hashlib.file_digest(raw_file, "sha256").hexdigest()
    if path.stat().st_size != source["size_bytes"] or checksum != source["sha256"]:
        raise ValueError(f"Snapshot verification failed for {path}; file left unchanged.")


def main() -> None:
    source = json.loads((ROOT / "data/source.json").read_text())
    destination = ROOT / source["local_path"]
    destination.parent.mkdir(parents=True, exist_ok=True)

    print(f"Dataset: {source['dataset_id']}")
    print(f"Revision: {source['revision']}")
    if destination.exists():
        verify(destination, source)
        print("Existing raw file verified; no download needed.")
    else:
        temporary = destination.with_suffix(".parquet.part")
        try:
            print(f"Downloading: {source['download_url']}", flush=True)
            with urlopen(source["download_url"], timeout=60) as response:
                with temporary.open("wb") as output:
                    shutil.copyfileobj(response, output)
            verify(temporary, source)
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)

    print(f"Raw file: {destination.relative_to(ROOT)} ({destination.stat().st_size:,} bytes)")
    print(f"SHA-256 verified: {source['sha256']}")


if __name__ == "__main__":
    main()
