"""Download the raw UCI Online Retail II data (public, no login).

Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii
Chen, D. (2012). Online Retail II. UCI Machine Learning Repository. CC BY 4.0.
"""
from pathlib import Path
import urllib.request
import zipfile

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    zip_path = RAW / "online_retail_ii.zip"
    if not zip_path.exists():
        print("Downloading", URL)
        urllib.request.urlretrieve(URL, zip_path)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(RAW)
    print("Files:", sorted(p.name for p in RAW.iterdir()))


if __name__ == "__main__":
    main()
