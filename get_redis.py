import urllib.request
import zipfile
import os

URL = "https://github.com/tporadowski/redis/releases/download/v5.0.14.1/Redis-x64-5.0.14.1.zip"
ZIP_FILE = "redis-portable.zip"
EXTRACT_DIR = "redis-portable"

print("Downloading portable Redis...")
urllib.request.urlretrieve(URL, ZIP_FILE)

print("Extracting...")
with zipfile.ZipFile(ZIP_FILE, 'r') as zip_ref:
    zip_ref.extractall(EXTRACT_DIR)

os.remove(ZIP_FILE)
print(f"✅ Done! You can now run: .\\{EXTRACT_DIR}\\redis-server.exe")