from app.forecast import CashEvent, build_forecast

def test_income_and_spending_applied_on_correct_days():
    result=build_forecast(1000,100,200,3,[CashEvent(2,500)])
    assert [p["balance"] for p in result["points"]]==[900,1300,1200]
    assert result["ending_balance"]==1200
    assert result["first_reserve_breach_day"] is None

def test_first_reserve_breach_is_reported():
    result=build_forecast(300,100,150,3,[])
    assert result["first_reserve_breach_day"]==2
    assert result["reserve_status"]=="below_reserve"

def test_safe_to_spend_is_never_negative():
    result=build_forecast(0,100,500,30,[])
    assert result["safe_to_spend_daily_estimate"]==0
