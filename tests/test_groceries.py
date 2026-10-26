from src.groceries.grocery_engine import GroceryPriceAndSlipEngine

def test_needs_wants_classification():
    # Maize meal must be a NEED
    c_maize, r_maize, alt_maize, s_maize = GroceryPriceAndSlipEngine.classify_item("White Star Maize Meal 5kg")
    assert c_maize == "NEED"
    assert s_maize == 0.0

    # Cooking oil must be a NEED
    c_oil, _, _, _ = GroceryPriceAndSlipEngine.classify_item("Sunfoil Cooking Oil 2L")
    assert c_oil == "NEED"

    # Energy drink must be a WANT with an alternative recommendation
    c_energy, r_energy, alt_energy, s_energy = GroceryPriceAndSlipEngine.classify_item("Monster Energy Drink 500ml")
    assert c_energy == "WANT"
    assert "Energy drink" in r_energy
    assert s_energy > 0.0

    # Beer must be a WANT
    c_beer, _, _, s_beer = GroceryPriceAndSlipEngine.classify_item("Castle Lite Beer 6-pack")
    assert c_beer == "WANT"
    assert s_beer > 0.0

def test_grocery_basket_comparison():
    basket_ids = ["staple_maize_5kg", "staple_oil_2l", "want_coke_2l"]
    result = GroceryPriceAndSlipEngine.compare_grocery_basket(basket_ids)

    assert len(result.items) == 3
    assert result.potential_savings_zar > 0.0
    assert result.total_needs_cost_zar > 0.0
    assert result.total_wants_cost_zar > 0.0
    assert result.wants_percentage_of_basket > 0.0
    # USave or Boxer should be cheaper than Pick n Pay or Checkers
    assert result.store_totals_zar[result.cheapest_store] <= result.store_totals_zar[result.priciest_store]

def test_till_slip_parser_and_analyzer():
    sample_slip = """
    SHOPRITE CHECKERS (PTY) LTD
    STORE: JHB CBD - BREE ST
    TAX INVOICE / TILL SLIP
    DATE: 08/10/2026 14:22

    WHITE STAR MAIZE 5KG           R69.99 *
    SUNFOIL COOKING OIL 2L         R74.99 *
    ALBANY WHITE BREAD             R18.99 *
    COCA COLA 2L                   R28.99
    SIMBA CHIPS SMOKED BEEF        R19.99
    CADBURY SLAB 150G              R32.99
    CLOVER FRESH MILK 2L           R36.99 *
    KOO BAKED BEANS 410G           R16.49 *
    TOTAL                         R299.43
    """

    res = GroceryPriceAndSlipEngine.parse_and_analyze_till_slip(sample_slip, language="isiZulu")

    assert res.store_detected == "Shoprite"
    assert res.slip_date == "08/10/2026"
    assert len(res.items) == 8
    assert res.total_spent_zar > 200.0
    assert res.total_needs_zar > 0.0
    assert res.total_wants_zar > 0.0
    # Needs: Maize, Oil, Bread, Milk, Beans
    # Wants: Coke, Chips, Cadbury
    assert res.wants_percentage > 20.0
    assert res.recommended_sweep_from_savings_zar > 0.0
    assert "isiZulu" in res.actionable_advice_vernacular or "R" in res.actionable_advice_vernacular
