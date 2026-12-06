import boto3
import os
from botocore import UNSIGNED
from botocore.config import Config

# Set up an anonymous connection to the public S3 bucket
s3 = boto3.client('s3', config=Config(signature_version=UNSIGNED))
bucket_name = 'physionet-open'
prefix = 'challenge-2019/1.0.0/training/training_setA/'
local_dir = 'data/training_setA'

os.makedirs(local_dir, exist_ok=True)

print("Listing files in the public S3 bucket...")
paginator = s3.get_paginator('list_objects_v2')
pages = paginator.paginate(Bucket=bucket_name, Prefix=prefix)

files_to_download = []
for page in pages:
    if 'Contents' in page:
        for obj in page['Contents']:
            if obj['Size'] > 0:
                files_to_download.append(obj['Key'])

print(f"Found {len(files_to_download)} files. Starting download...")

for i, key in enumerate(files_to_download):
    filename = os.path.basename(key)
    local_path = os.path.join(local_dir, filename)
    
    # Skip if file already exists
    if os.path.exists(local_path):
        continue
        
    if i % 500 == 0:
        print(f"Downloading file {i}/{len(files_to_download)}...")
        
    try:
        s3.download_file(bucket_name, key, local_path)
    except Exception as e:
        print(f"Error downloading {filename}: {e}")

print("\n✅ Download complete! You can now run prepare_vitals.py")