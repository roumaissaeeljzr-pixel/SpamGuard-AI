"""Download the official UCI SMS Spam Collection without committing raw messages."""
import io
import urllib.request
import zipfile
from pathlib import Path

SOURCE = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "SMSSpamCollection"


def main():
    DATA.parent.mkdir(parents=True, exist_ok=True)
    if DATA.exists():
        print(f"Dataset already present: {DATA}")
        return
    with urllib.request.urlopen(SOURCE, timeout=60) as response:
        content = response.read()
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        DATA.write_bytes(archive.read("SMSSpamCollection"))
    print(f"Downloaded official UCI dataset: {DATA} ({DATA.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
