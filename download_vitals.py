import urllib.request
import os
import sys

# Direct link to the public AWS mirror for PhysioNet 2019
URL = "https://physionet-open.s3.amazonaws.com/challenge-2019/1.0.0/training/training_setA.zip"
OUT_FILE = "training_setA.zip"

if os.path.exists(OUT_FILE):
    print("Zip file already exists. Skipping download.")
else:
    print("Downloading training_setA.zip (1.5 GB)...")
    print("This will take 5-10 minutes depending on your internet speed.")
    
    def report_progress(block_num, block_size, total_size):
        read_so_far = block_num * block_size
        if total_size > 0:
            percent = read_so_far * 1e2 / total_size
            # Only print every 5% to avoid spamming the terminal
            if int(percent) % 5 == 0:
                sys.stdout.write(f"\rProgress: {percent:5.1f}% ({read_so_far/1e6:.1f} MB / {total_size/1e6:.1f} MB)")
                sys.stdout.flush()

    try:
        urllib.request.urlretrieve(URL, OUT_FILE, reporthook=report_progress)
        print("\n✅ Download complete!")
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        print("If this fails, you must use a browser to download it manually from physionet.org.")