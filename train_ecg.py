# train_ecg.py
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
import os

if not os.path.exists("data/ecg_beats.npz"):
    print("ERROR: data/ecg_beats.npz not found. Run prepare_ecg.py first.")
    exit()

print("Loading data...")
d = np.load("data/ecg_beats.npz")
X, y = d["X"][:, None, :], d["y"] 

idx = np.random.permutation(len(X))
X, y = X[idx], y[idx]

s = int(0.85 * len(X))
Xtr = torch.tensor(X[:s]); ytr = torch.tensor(y[:s])
Xte = torch.tensor(X[s:]); yte = torch.tensor(y[s:])

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.f = nn.Sequential(
            nn.Conv1d(1, 32, 7, padding=3),  nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(32, 64, 5, padding=2), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(64, 64, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool1d(4),
        )
        self.c = nn.Linear(64 * 4, 4)
        
    def forward(self, x): 
        return self.c(self.f(x).flatten(1))

print("Initializing model...")
m = Net()
opt = torch.optim.Adam(m.parameters(), 1e-3)
loss_fn = nn.CrossEntropyLoss()
dl = DataLoader(TensorDataset(Xtr, ytr), batch_size=128, shuffle=True)

print("Starting training (10 epochs)...")
epochs = 10
for ep in range(epochs):
    m.train()
    running_loss = 0.0
    for xb, yb in dl:
        opt.zero_grad()
        out = m(xb)
        loss = loss_fn(out, yb)
        loss.backward()
        opt.step()
        running_loss += loss.item()
        
    m.eval()
    with torch.no_grad():
        preds = m(Xte).argmax(1)
        acc = (preds == yte).float().mean().item()
        
    print(f"Epoch {ep+1:02d}/{epochs} | Loss: {running_loss/len(dl):.4f} | Test Acc: {acc:.4f}")

os.makedirs("models", exist_ok=True)
m.eval()
traced = torch.jit.trace(m, torch.zeros(1, 1, 252))
traced.save("models/ecg_model.pt")
print("\n✅ Success! Model saved to models/ecg_model.pt")