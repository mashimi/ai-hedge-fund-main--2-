
import pytest
from src.agents.ben_graham import (
    analyze_earnings_stability,
    analyze_financial_strength,
    analyze_valuation_graham
)
from src.data.models import FinancialMetrics, LineItem

@pytest.fixture
def mock_financial_line_items():
    items = []
    for i in range(5):
        # 5 years of positive EPS
        items.append(LineItem(
            ticker="TEST",
            report_period=f"202{4-i}-12-31",
            period="annual",
            currency="USD",
            earnings_per_share=5 + i, # 5, 6, 7, 8, 9 (Old to New? No, usually new first in lists)
            # Actually, let's make it explicitly sorted in the test if needed.
            # The agent code assumes: 
            # eps_vals = [item.earnings_per_share for item in financial_line_items]
            # if eps_vals[0] > eps_vals[-1]: check if latest > oldest
            
            revenue=1000,
            net_income=100,
            book_value_per_share=20,
            total_assets=1000,
            total_liabilities=400,
            current_assets=600,
            current_liabilities=200,
            outstanding_shares=1000000,
            dividends_and_other_cash_distributions=-1, # Paid dividends
        ))
    return items

def test_analyze_earnings_stability(mock_financial_line_items):
    # Mock items are new to old (usually how APIs return)
    # eps: 5, 6, 7, 8, 9 (if i=0 is 2024). Wait loop:
    # i=0: 2024, eps=5.
    # i=4: 2020, eps=9.
    # checking logic: eps_vals[0] (5) > eps_vals[-1] (9) -> False.
    # Let's adjust mock to have growth.
    
    items = []
    for i in range(5):
        # i=0 (New): 10
        # i=4 (Old): 6
        items.append(LineItem(
            ticker="TEST",
            report_period=f"202{4-i}-12-31",
            period="annual",
            currency="USD",
            earnings_per_share=10 - i
        ))
    
    # Pass dummy metrics as the function checks if metrics is truthy
    result = analyze_earnings_stability(items)
    # 1. Positive EPS: All positive -> +3
    # 2. Growth: 10 > 6 -> +1
    # Total: 4
    assert result["score"] == 4
    assert "EPS was positive in all" in result["details"]
    assert "EPS grew" in result["details"]

def test_analyze_financial_strength(mock_financial_line_items):
    # Current Assets 600, Current Liab 200 -> Ratio 3.0 (> 2.0) -> +2
    # Debt 400, Assets 1000 -> Ratio 0.4 (< 0.5) -> +2
    # Dividends: yes -> +1
    # Total: 5
    result = analyze_financial_strength(mock_financial_line_items)
    assert result["score"] == 5
    assert "Current ratio" in result["details"]
    assert "Debt ratio" in result["details"]

def test_analyze_valuation_graham(mock_financial_line_items):
    # Market Cap: Need to pass it.
    # Latest item: 
    # Current Assets 600
    # Total Lia 400
    # NCAV = 200
    # Shares 1M.
    # NCAV/Share = 0.0002
    
    # Graham Number:
    # EPS = 5 (from i=0 loop above in mock_financial_line_items, wait I redefined it in local test function but not fixture)
    # Using fixture:
    # i=0: eps=5. BVPS=20.
    # G = sqrt(22.5 * 5 * 20) = sqrt(2250) = 47.4
    
    # Market Cap scenarios:
    
    # 1. Undervalued: Price 10 (Market Cap 10M)
    market_cap_undervalued = 10_000_000
    # Price = 10. G = 47.4. Margin = (47.4 - 10)/10 = 3.74 (>0.5) -> score +3
    
    result = analyze_valuation_graham(mock_financial_line_items, market_cap_undervalued)
    assert result["score"] >= 3
    assert "Graham Number" in result["details"]
    
    # 2. Net-Net
    # NCAV = 200. Market Cap = 100. (Deep value)
    # Update mock for Net-Net
    item = LineItem(
        ticker="TEST",
        report_period="2024",
        period="annual",
        currency="USD",
        current_assets=1000,
        total_liabilities=100,
        outstanding_shares=100,
        book_value_per_share=10,
        earnings_per_share=1
    )
    # NCAV = 900.
    # Market Cap = 500.
    # NCAV > MC.
    result = analyze_valuation_graham([item], 500)
    assert "NCAV > Market Cap" in result["details"]
    assert result["score"] >= 4
