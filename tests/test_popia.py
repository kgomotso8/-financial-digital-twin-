from src.security.popia import POPIAComplianceEngine

def test_popia_pseudonymization():
    raw_id = "8901015009087"  # SA ID format
    pseudo_1 = POPIAComplianceEngine.pseudonymize_identifier(raw_id)
    pseudo_2 = POPIAComplianceEngine.pseudonymize_identifier(raw_id)
    assert pseudo_1.startswith("POPIA_PSEUDO_")
    assert pseudo_1 == pseudo_2  # Deterministic HMAC
    assert raw_id not in pseudo_1

def test_popia_delete_my_twin_cascading():
    twin_id = "ZA_DRIVER_TEST_DELETE"
    mock_store = {
        "twins": {twin_id: {"balance": 500}},
        "transactions": {twin_id: [1, 2, 3, 4]},
        "forecasts": {twin_id: {"forecast": "data"}},
        "rl_states": {twin_id: {"state": "active"}}
    }

    receipt = POPIAComplianceEngine.execute_delete_my_twin(twin_id, mock_store)

    assert receipt["status"] == "PERMANENTLY_DELETED"
    assert receipt["cloud_region_purged"] == "af-south-1"
    assert "cryptographic_erasure_certificate" in receipt
    assert twin_id not in mock_store["twins"]
    assert twin_id not in mock_store["transactions"]
    assert twin_id not in mock_store["forecasts"]
    assert twin_id not in mock_store["rl_states"]
