"""Download and verify the four CSVs used by the FasterRisk regression tests."""

import csv
import hashlib
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from requests.exceptions import RequestException

from fasterrisk.utils import download_file_from_google_drive


# Google Drive IDs and SHA-256 hashes of the final files consumed by pytest.
DATASETS = {
    "adult_train_data.csv": (
        "1nuWn0QVG8tk3AN4I4f3abWLcFEP3WPec",
        "981d358a2c4fff2206acffb475b4daabe053b99df89dd3b897ccae3ba5013e6c",
    ),
    "adult_test_data.csv": (
        "1TyBO02LiGfHbatPWU4nzc8AndtIF-7WH",
        "8fd6e223dad8c37326c0da55fbda7dc0db05efcfd479b4b3b7da623aebabd734",
    ),
    "pima_original_data.csv": (
        "184JhmJiSEUiBCo8ySAD8adDn_S9rjmjM",
        "45278fc0d33532a28bbb455d690f239516dcd5fda319188084d540c7ff7f222c",
    ),
    "fico_data.csv": (
        "1zYQqvDaRVt1FqoHBIakQZJJxTgacfgWt",
        "f883e805c185d7100d056a2fe8d66547829aadf4bed384a271ca5703a2eedc69",
    ),
}
MAX_RETRIES = 3


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def convert_fico(source, destination):
    """Move RiskPerformance from last to first, preserving feature order."""
    with (
        source.open(encoding="utf-8", newline="") as src,
        destination.open("w", encoding="utf-8", newline="") as dst,
    ):
        writer = csv.writer(dst, lineterminator="\n")
        for row in csv.reader(src, delimiter=";"):
            writer.writerow(row[-1:] + row[:-1])


def prepare_file(destination, file_id, expected_hash):
    if destination.is_file() and sha256(destination) == expected_hash:
        print(f"Already verified {destination.name}")
        return

    # Keep downloads on the same filesystem so only a verified file replaces the CSV.
    for attempt in range(MAX_RETRIES + 1):
        try:
            with TemporaryDirectory(dir=destination.parent) as temp:
                print(f"Downloading {destination.name}", flush=True)
                path = Path(temp) / destination.name
                download_file_from_google_drive(file_id, path)
                if destination.name == "fico_data.csv":
                    converted = Path(temp) / "converted.csv"
                    convert_fico(path, converted)
                    path = converted
                if sha256(path) != expected_hash:
                    raise ValueError("SHA-256 mismatch")
                path.replace(destination)
            print(f"Verified {destination.name}")
            return
        except (RequestException, ValueError, csv.Error) as error:
            if attempt == MAX_RETRIES:
                sys.exit(f"Failed to prepare {destination.name} after {attempt + 1} attempts ({error})")
            print(f"Retrying {destination.name} ({error})", file=sys.stderr)
            time.sleep(2**attempt)


if __name__ == "__main__":
    test_dir = Path(__file__).resolve().parent
    for name, (file_id, expected_hash) in DATASETS.items():
        prepare_file(test_dir / name, file_id, expected_hash)
