# prepare_ecg.py
import wfdb
import numpy as np
from tqdm import tqdm
import os

# Check if the data folder exists to prevent confusion
if not os.path.exists("data/mitdb"):
    print("ERROR: 'data/mitdb' folder not found. Did you run the download command?")
    exit()

RECORDS = ["100","101","102","103","104","105","106","107","108","109",
           "111","112","113","114","115","116","117","118","119","121",
           "122","123","124","200","201","202","203","205","207","208",
           "209","210","212","213","214","215","217","219","220","221",
           "222","223","228","230","231","232","233","234"]

# AAMI standard 4-class mapping
MAP = {"N":"N","L":"N","R":"N","e":"N","j":"N",
       "A":"S","a":"S","J":"S","S":"S",
       "V":"V","E":"V",
       "F":"F"}
CLASSES = ["N","S","V","F"]

# Window size: 108 samples before R-peak, 144 after (total 252)
PRE, POST = 108, 144

X, y = [], []
print("Extracting ECG beats from MIT-BIH...")

for rec in tqdm(RECORDS):
    try:
        # Read signal and annotations
        sig, _ = wfdb.rdsamp(f"data/mitdb/{rec}")
        ann = wfdb.rdann(f"data/mitdb/{rec}", "atr")
        
        lead = sig[:, 0] # Use MLII lead
        
        for pos, sym in zip(ann.sample, ann.symbol):
            if sym not in MAP: 
                continue
            if pos - PRE < 0 or pos + POST > len(lead): 
                continue
                
            # Extract beat window
            beat = lead[pos-PRE:pos+POST]
            
            # Normalize (Z-score)
            beat = (beat - beat.mean()) / (beat.std() + 1e-6)
            
            X.append(beat.astype(np.float32))
            y.append(CLASSES.index(MAP[sym]))
    except Exception as e:
        print(f"Skipping record {rec}: {e}")

X, y = np.array(X), np.array(y)
np.savez("data/ecg_beats.npz", X=X, y=y)

print(f"\nSaved to data/ecg_beats.npz")
print(f"Shape: {X.shape}")
print(f"Class counts [N, S, V, F]: {np.bincount(y)}")