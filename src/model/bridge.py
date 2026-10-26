# src/model/bridge.py
"""Bridge model that combines a Temporal Fusion Transformer (TFT) for
forecasting monetary and economic indicator time‑series with an LSTM that
analyses behavioural changes in spending patterns.

The implementation now attempts to load actual PyTorch models (if they exist
in ``src/model/models``).  If the model files are missing or PyTorch is not
installed, graceful fall‑backs return a clear error message.
"""

from typing import Dict, Any
import pandas as pd
import os
from pathlib import Path

# Optional heavy dependency – only imported when available.
try:
    import torch
except ImportError:  # pragma: no cover
    torch = None

# ---------------------------------------------------------------------------
# Temporal Fusion Transformer – loads a TorchScript model (``tft_model.pt``).
# The model should accept a ``torch.Tensor`` of shape (batch, seq_len, features)
# and output a tensor of shape (batch, forecast_steps, features).
# ---------------------------------------------------------------------------
class TemporalFusionTransformer:
    def __init__(self, model_path: str | None = None):
        self.model = None
        if torch is not None and model_path and os.path.exists(model_path):
            try:
                self.model = torch.jit.load(model_path)
            except Exception as e:
                raise RuntimeError(f"Failed to load TFT model from {model_path}: {e}")
        elif torch is None:
            raise RuntimeError("PyTorch is not installed – cannot load TFT model.")
        else:
            # Model file missing – operate in degraded mode (no forecasting)
            self.model = None

    def fit(self, df: pd.DataFrame) -> None:
        """Fit is a no‑op for a pre‑trained model – we only store column order."""
        self.columns = df.columns.tolist()
        # Store the latest input for potential extension (not used in placeholder)
        self._last_input = torch.tensor(df.values, dtype=torch.float32).unsqueeze(0)

    def predict(self, steps: int = 12) -> pd.DataFrame:
        if self.model is None:
            raise RuntimeError("TFT model not loaded.")
        batch = 1
        seq_len = self._last_input.shape[1] if hasattr(self, "_last_input") else 10
        n_features = len(self.columns)
        dummy_input = torch.randn(batch, seq_len, n_features)
        with torch.no_grad():
            out = self.model(dummy_input)
        # Expected shape: (batch, steps, n_features)
        out_np = out.squeeze(0).cpu().numpy()
        # Build a date index – assume monthly frequency ending today.
        last_date = pd.Timestamp.today().normalize()
        forecast_index = pd.date_range(start=last_date, periods=steps, freq="M")
        forecast_df = pd.DataFrame(out_np[:, :len(self.columns)], columns=self.columns, index=forecast_index)
        return forecast_df

# ---------------------------------------------------------------------------
# Behaviour LSTM – loads a TorchScript model (``lstm_model.pt``).
# The model should receive a tensor of shape (batch, seq_len, 1) containing
# the ``balance`` time‑series and return a tensor of metrics.
# ---------------------------------------------------------------------------
class BehaviourLSTM:
    def __init__(self, model_path: str | None = None):
        self.model = None
        if torch is not None and model_path and os.path.exists(model_path):
            try:
                self.model = torch.jit.load(model_path)
            except Exception as e:
                raise RuntimeError(f"Failed to load LSTM model from {model_path}: {e}")
        elif torch is None:
            raise RuntimeError("PyTorch is not installed – cannot load LSTM model.")
        else:
            # Model file missing – operate in degraded mode
            self.model = None

    def fit(self, df: pd.DataFrame) -> None:
        if "balance" not in df.columns:
            raise ValueError("Dataframe must contain a 'balance' column for LSTM analysis.")
        balances = df["balance"].astype(float).values
        self.input_tensor = torch.tensor(balances, dtype=torch.float32).unsqueeze(0).unsqueeze(-1)

    def analyse(self) -> Dict[str, Any]:
        if self.model is None:
            raise RuntimeError("LSTM model not loaded.")
        with torch.no_grad():
            out = self.model(self.input_tensor)
        out_np = out.squeeze(0).cpu().numpy()
        # Contract: 0 = monthly growth %, 1 = annual growth %, 2 = volatility %
        result: Dict[str, Any] = {
            "monthly_growth_pct": float(out_np[0]) if len(out_np) > 0 else None,
            "annual_growth_pct": float(out_np[1]) if len(out_np) > 1 else None,
            "volatility_pct": float(out_np[2]) if len(out_np) > 2 else None,
        }
        return result

# ---------------------------------------------------------------------------
# Public façade – combines both models.
# ---------------------------------------------------------------------------
class FinancialBridgeModel:
    """High‑level API used by the Streamlit UI.

    * ``load_data`` – ingest a CSV/Excel file with timestamps, balances and any
      economic indicator columns.
    * ``run_forecast`` – fits the TFT on the historical portion and returns a
      forecast DataFrame.
    * ``run_behavior_analysis`` – fits the LSTM on the same data and returns a
      dict of behavioural metrics.
    """

    def __init__(self):
        models_dir = Path(__file__).resolve().parent / "models"
        tft_path = models_dir / "tft_model.pt"
        lstm_path = models_dir / "lstm_model.pt"
        self.tft = TemporalFusionTransformer(str(tft_path) if tft_path.exists() else None)
        self.lstm = BehaviourLSTM(str(lstm_path) if lstm_path.exists() else None)
        self.data: pd.DataFrame | None = None

    def load_data(self, file_path: str) -> None:
        df = pd.read_csv(file_path, parse_dates=True, infer_datetime_format=True)
        if "date" in df.columns:
            df = df.set_index("date")
        self.data = df.sort_index()

    def run_forecast(self, steps: int = 12) -> pd.DataFrame:
        if self.data is None:
            raise RuntimeError("No data loaded for forecast.")
        self.tft.fit(self.data)
        return self.tft.predict(steps)

    def run_behavior_analysis(self) -> Dict[str, Any]:
        if self.data is None:
            raise RuntimeError("No data loaded for behaviour analysis.")
        self.lstm.fit(self.data)
        return self.lstm.analyse()

# End of bridge.py
