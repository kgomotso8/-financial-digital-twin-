from src.ml.forecaster import CashFlowQuantileForecaster
from src.ml.synthetic_data import generate_south_african_gig_history

def test_forecaster_generates_30_days():
    forecaster = CashFlowQuantileForecaster()
    df_hist = generate_south_african_gig_history("TEST_TWIN_FC", days=45, base_balance=800.0)
    
    feats, targets = forecaster.extract_features_and_targets(df_hist)
    assert len(feats) > 0
    assert len(targets) > 0

    forecaster.fit(feats, targets)
    result = forecaster.predict_30_day_trajectory(
        twin_id="TEST_TWIN_FC",
        current_balance=800.0,
        last_7_days_mean=780.0,
        last_7_days_std=150.0
    )

    assert len(result.horizons) == 30
    assert result.horizons[0].day == 1
    assert result.horizons[29].day == 30
    # Monotonic property check on horizon: q10 <= q50 <= q90
    for h in result.horizons:
        assert h.q_10_downside_zar <= h.q_50_median_zar
        assert h.q_50_median_zar <= h.q_90_upside_zar
