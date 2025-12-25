import json
import torch
import torch.nn as nn
import pandas as pd
from torch.utils.data import DataLoader, TensorDataset
import joblib
import os

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

FEATURES_PATH = "data/processed/features.json"
MODEL_PATH = "models/autoencoder_model.pt"

class AutoEncoder(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 8)
        )
        self.decoder = nn.Sequential(
            nn.Linear(8, 16),
            nn.ReLU(),
            nn.Linear(16, input_dim)
        )

    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded

def train_autoencoder():
    with open(FEATURES_PATH, "r") as f:
        features = json.load(f)

    df = pd.DataFrame(features)
    X = torch.tensor(df.values, dtype=torch.float32)

    dataset = TensorDataset(X)
    loader = DataLoader(dataset, batch_size=16, shuffle=True)

    model = AutoEncoder(input_dim=X.shape[1]).to(DEVICE)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

    epochs = 30
    for epoch in range(epochs):
        total_loss = 0
        for batch in loader:
            data = batch[0].to(DEVICE)
            optimizer.zero_grad()
            output = model(data)
            loss = criterion(output, data)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        print(f"Epoch {epoch+1}/{epochs}, Loss: {total_loss:.4f}")

    os.makedirs("models", exist_ok=True)
    torch.save(model.state_dict(), MODEL_PATH)
    print("Autoencoder trained and saved.")

    return model, df

def detect_anomalies(model, df):
    X = torch.tensor(df.values, dtype=torch.float32).to(DEVICE)
    with torch.no_grad():
        recon = model(X)
        loss = torch.mean((X - recon) ** 2, dim=1)

    df["reconstruction_error"] = loss.cpu().numpy()
    return df

if __name__ == "__main__":
    model, df = train_autoencoder()
    results = detect_anomalies(model, df)

    results.to_csv("data/processed/autoencoder_results.csv", index=False)
    print("Autoencoder anomaly scores saved.")
