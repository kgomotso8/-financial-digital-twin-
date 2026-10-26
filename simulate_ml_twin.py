import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.brain.behavior_analyzer import FinancialBehaviorAnalyzer
from src.ml.behavioral_ml import BehavioralMLCore

def run_simulation():
    print("\n" + "="*60)
    print("KGRINXT: Advanced Behavioral ML Simulation")
    print("="*60)

    # 1. Setup Mock Data (1 month of historical data + 1 anomalous day)
    analyzer = FinancialBehaviorAnalyzer()
    ml_core = BehavioralMLCore()
    
    # Generate normal historical data (Random but stable)
    dates = [datetime.now() - timedelta(days=i) for i in range(30, 0, -1)]
    history_logs = []
    for d in dates:
        # Normal daily spending: R150 - R300
        amount = np.random.uniform(150, 300)
        history_logs.append({
            'date': d,
            'description': 'Shoprite Checkers',
            'amount': amount
        })
    
    df_history = pd.DataFrame(history_logs)
    
    print("\n[1/4] Training Behavioral ML Models...")
    ml_core.train_anomaly_engine(df_history)
    print("SUCCESS: Models trained on 30-day historical baseline.")

    # 2. Simulate a "Messy" Transaction Log for Today
    print("\n[2/4] Ingesting Raw Transaction Log (Today)...")
    raw_today = [
        {'date': datetime.now(), 'description': 'TST* COFFEE SHOP #4521 NY', 'amount': 45.00},
        {'date': datetime.now(), 'description': 'SHELL FUEL GAUTENG', 'amount': 450.00},
        {'date': datetime.now(), 'description': 'CASINO ROYAL LUXURY', 'amount': 1200.00}, # The Anomaly
        {'date': datetime.now(), 'description': 'NETFLIX SUBSCRIPTION', 'amount': 159.00},
    ]
    
    cleaned_txs = analyzer.process_transaction_log(raw_today)
    print(f"Cleaned {len(cleaned_txs)} transactions.")
    for tx in cleaned_txs:
        print(f"  - {tx.raw_string} -> {tx.merchant} [{tx.category}:{tx.sub_category}] (R{tx.amount})")

    # 3. Behavioral Anomaly Detection
    print("\n[3/4] Analyzing Behavioral Patterns...")
    df_today = pd.DataFrame([{'date': datetime.now(), 'amount': sum(t.amount for t in cleaned_txs)}])
    anomaly_result = ml_core.detect_behavioral_anomaly(df_today)
    
    if anomaly_result['is_anomaly']:
        print(f"WARNING: BEHAVIORAL ANOMALY DETECTED!")
        print(f"   Confidence: {anomaly_result['confidence']*100}%")
        print(f"   Reason: {anomaly_result['reason']}")
    else:
        print("SUCCESS: Spending pattern matches historical baseline.")

    # 4. XGBoost Savings Forecast
    print("\n[4/4] Predicting Savings Potential (XGBoost)...")
    savings_potential = ml_core.forecast_savings_potential(df_history)
    print(f"Predicted Surplus for next period: R{savings_potential}")
    print("\n" + "="*60)
    print("SIMULATION COMPLETE")
    print("="*60)

if __name__ == "__main__":
    run_simulation()
