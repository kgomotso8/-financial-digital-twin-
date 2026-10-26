from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
import torch
import torch.nn as nn

class DeepBehavioralAutoencoder(nn.Module):
    """
    Lightweight Deep Learning Autoencoder.
    Compresses high-dimensional gig transaction state vectors into latent representations
    and calculates reconstruction loss to detect financial anomaly shocks.
    """
    def __init__(self, input_dim: int = 5, latent_dim: int = 2):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 8),
            nn.ReLU(),
            nn.Linear(8, latent_dim)
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 8),
            nn.ReLU(),
            nn.Linear(8, input_dim)
        )

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        latent = self.encoder(x)
        reconstructed = self.decoder(latent)
        return latent, reconstructed


class UnsupervisedBehavioralEngine:
    """
    Unsupervised Learning Module for the Right Hemisphere of the Digital Twin.
    - Discovers latent worker archetypes via K-Means without manual labels.
    - Uses Deep Autoencoder & Isolation Forest to detect anomalous cash drain shocks.
    """
    ARCHETYPE_DESCRIPTIONS = {
        0: {
            "name": "The High-Stamina Night Hawk",
            "desc": "High late-night trip concentration, volatile surge earnings, and elevated fuel-to-income expenditure.",
            "empathy_tone": "Alert, energetic, nighttime focus. Prioritizes quick emergency cash access and fuel hedging."
        },
        1: {
            "name": "The Township Community Operator",
            "desc": "Consistent daytime urban/township routes, moderate volatility, regular spaza & stokvel contributions.",
            "empathy_tone": "Community-centric, stable, community savings-focused. Encourages rotational stokvel buffer growth."
        },
        2: {
            "name": "The Month-End Surge Sprinter",
            "desc": "Extreme surge activity during SASSA & salary week (25th-2nd), followed by a steep mid-month cash drought.",
            "empathy_tone": "Disciplined survival coach. Constrains discretionary spending during mid-month liquidity crunches."
        },
        3: {
            "name": "The High-Efficiency Buffer Builder",
            "desc": "Low discretionary spending leakage, highly consistent daily kilometers, and steady micro-savings momentum.",
            "empathy_tone": "Affirming, optimistic wealth builder. Maximizes high-yield pocket growth and PayShap sweeps."
        }
    }

    def __init__(self):
        self.kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
        self.iso_forest = IsolationForest(contamination=0.08, random_state=42)
        self.autoencoder = DeepBehavioralAutoencoder(input_dim=5, latent_dim=2)
        self.is_fitted = False
        self._init_pretraining()

    def _init_pretraining(self):
        """
        Pre-fits the unsupervised models on representative South African informal worker behavior spaces.
        """
        # Feature space: [volatility_7d, fuel_ratio, night_ratio, weekend_ratio, discretionary_leakage]
        synthetic_archetype_features = np.array([
            # Night Hawks
            [0.65, 0.38, 0.70, 0.60, 0.28],
            [0.70, 0.42, 0.75, 0.65, 0.25],
            [0.60, 0.36, 0.68, 0.58, 0.30],
            # Community Operators
            [0.25, 0.22, 0.15, 0.30, 0.15],
            [0.28, 0.24, 0.18, 0.32, 0.14],
            [0.22, 0.20, 0.12, 0.28, 0.18],
            # Month-End Sprinters
            [0.85, 0.32, 0.40, 0.80, 0.38],
            [0.90, 0.35, 0.45, 0.85, 0.42],
            [0.82, 0.30, 0.38, 0.78, 0.35],
            # Buffer Builders
            [0.18, 0.20, 0.20, 0.35, 0.08],
            [0.15, 0.18, 0.22, 0.30, 0.06],
            [0.19, 0.21, 0.18, 0.32, 0.09],
        ], dtype=np.float32)

        self.kmeans.fit(synthetic_archetype_features)
        self.iso_forest.fit(synthetic_archetype_features)

        # Quick pre-train autoencoder
        tensor_data = torch.from_numpy(synthetic_archetype_features)
        optimizer = torch.optim.Adam(self.autoencoder.parameters(), lr=0.03)
        loss_fn = nn.MSELoss()
        for _ in range(80):
            optimizer.zero_grad()
            _, recon = self.autoencoder(tensor_data)
            loss = loss_fn(recon, tensor_data)
            loss.backward()
            optimizer.step()

        self.is_fitted = True

    def extract_worker_behavioral_vector(self, df_history: pd.DataFrame) -> np.ndarray:
        """
        Extracts 5 key normalized behavioral dimensions from recent transactions.
        """
        if df_history is None or len(df_history) < 5:
            return np.array([0.45, 0.28, 0.35, 0.45, 0.20], dtype=np.float32)

        df = df_history.copy()
        df["hour"] = pd.to_datetime(df["timestamp"]).dt.hour
        df["dow"] = pd.to_datetime(df["timestamp"]).dt.day_of_week

        total_inflow = df[df["amount_zar"] > 0]["amount_zar"].sum() or 1.0
        fuel_debit = abs(df[df["category"] == "fuel_expense"]["amount_zar"].sum())
        fuel_ratio = min(1.0, fuel_debit / total_inflow)

        night_txs = len(df[df["hour"] >= 19])
        night_ratio = min(1.0, night_txs / len(df))

        weekend_inflow = df[(df["amount_zar"] > 0) & (df["dow"].isin([4, 5, 6]))]["amount_zar"].sum()
        weekend_ratio = min(1.0, weekend_inflow / total_inflow)

        balances = df["running_balance_zar"].values
        volatility = min(1.0, np.std(balances) / (np.mean(balances) + 1e-4))
        leakage_ratio = 0.22  # baseline estimate

        return np.array([volatility, fuel_ratio, night_ratio, weekend_ratio, leakage_ratio], dtype=np.float32)

    def discover_archetype(self, feature_vector: np.ndarray) -> Dict[str, Any]:
        """
        Unsupervised K-Means clustering assigning the user to a discovered behavioral persona.
        """
        feat_2d = feature_vector.reshape(1, -1)
        cluster_id = int(self.kmeans.predict(feat_2d)[0])
        archetype_info = self.ARCHETYPE_DESCRIPTIONS.get(cluster_id, self.ARCHETYPE_DESCRIPTIONS[0])

        return {
            "cluster_id": cluster_id,
            "archetype_name": archetype_info["name"],
            "description": archetype_info["desc"],
            "empathy_tone": archetype_info["empathy_tone"],
            "feature_vector": feature_vector.tolist()
        }

    def detect_deep_anomalies(self, feature_vector: np.ndarray) -> Dict[str, Any]:
        """
        Combines Deep Autoencoder Reconstruction Loss with Isolation Forest anomaly score.
        """
        feat_tensor = torch.from_numpy(feature_vector).float().unsqueeze(0)
        self.autoencoder.eval()
        with torch.no_grad():
            latent, recon = self.autoencoder(feat_tensor)
            loss_val = float(nn.MSELoss()(recon, feat_tensor).item())

        iso_score = float(self.iso_forest.decision_function(feature_vector.reshape(1, -1))[0])
        is_anomalous = loss_val > 0.08 or iso_score < -0.05

        severity = min(1.0, max(0.0, (loss_val * 6.0) + (0.5 - iso_score)))

        return {
            "anomaly_detected": is_anomalous,
            "anomaly_severity": round(severity, 3),
            "reconstruction_loss": round(loss_val, 4),
            "isolation_score": round(iso_score, 4),
            "latent_representation": latent.squeeze(0).numpy().tolist()
        }
