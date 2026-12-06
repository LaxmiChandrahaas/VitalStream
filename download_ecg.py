import urllib.request
import os

RECORDS = ["100","101","102","103","104","105","106","107","108","109",
           "111","112","113","114","115","116","117","118","119","121",
           "122","123","124","200","201","202","203","205","207","208",
           "209","210","212","213","214","215","217","219","220","221",
           "222","223","228","230","231","232","233","234"]
EXTS = [".dat", ".hea", ".atr"]
BASE_URL = "https://physionet.org/files/mitdb/1.0.0/"
OUT_DIR = "data/mitdb"

# Create the folder automatically
os.makedirs(OUT_DIR, exist_ok=True)

total = len(RECORDS) * len(EXTS)
count = 0

print(f"Downloading {total} files from MIT-BIH... This will take 2-3 minutes.")

for rec in RECORDS:
    for ext in EXTS:
        count += 1
        url = f"{BASE_URL}{rec}{ext}"
        filepath = os.path.join(OUT_DIR, f"{rec}{ext}")
        
        if os.path.exists(filepath):
            continue
            
        print(f"[{count}/{total}] Downloading {rec}{ext}...")
        try:
            urllib.request.urlretrieve(url, filepath)
        except Exception as e:
            print(f"Failed to download {rec}{ext}: {e}")

print("\n✅ Download complete! You can now run prepare_ecg.py")