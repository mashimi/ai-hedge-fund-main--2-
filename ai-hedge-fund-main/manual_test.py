
import sys
import os

# Ensure src is in path
sys.path.append(os.getcwd())

from src.agents.warren_buffett import (
    analyze_fundamentals,
    analyze_consistency,
    analyze_moat,
    analyze_management_quality,
    calculate_intrinsic_value
)
from src.agents.ben_graham import (
    analyze_earnings_stability,
    analyze_financial_strength,
    analyze_valuation_graham
)
from src.data.models import FinancialMetrics, LineItem

def test_warren_buffett():
    print("Testing Warren Buffett Agent...")
    
    # Mock Data
    metrics = [FinancialMetrics(
        ticker="TEST", report_period="2023", period="ttm", currency="USD",
        return_on_equity=0.20, debt_to_equity=0.4, operating_margin=0.18, current_ratio=2.0
    )]
    
    # Fundamentals
    res = analyze_fundamentals(metrics)
    if res["score"] == 7:
        print("  - analyze_fundamentals: PASS")
    else:
        print(f"  - analyze_fundamentals: FAIL (Score {res['score']})")

    # Consistency
    items = []
    for i in range(5):
        items.append(LineItem(ticker="TEST", report_period="2023", period="ttm", currency="USD",
                              net_income=100 - i*10))
    res = analyze_consistency(items)
    if res["score"] == 3:
        print("  - analyze_consistency: PASS")
    else:
        print(f"  - analyze_consistency: FAIL (Score {res['score']})")

def test_ben_graham():
    print("\nTesting Ben Graham Agent...")
    
    items = []
    for i in range(5):
        # Growing earnings: 10, 9, 8...
        items.append(LineItem(ticker="TEST", report_period="2023", period="annual", currency="USD",
                              earnings_per_share=10 - i,
                              current_assets=600, current_liabilities=200,
                              total_assets=1000, total_liabilities=400,
                              dividends_and_other_cash_distributions=-1,
                              outstanding_shares=1000,
                              book_value_per_share=20))
    
    # Earnings Stability
    res = analyze_earnings_stability([{}], items)
    if res["score"] == 4:
         print("  - analyze_earnings_stability: PASS")
    else:
         print(f"  - analyze_earnings_stability: FAIL (Score {res['score']})")

    # Financial Strength
    res = analyze_financial_strength(items)
    if res["score"] == 5:
        print("  - analyze_financial_strength: PASS")
    else:
        print(f"  - analyze_financial_strength: FAIL (Score {res['score']})")

if __name__ == "__main__":
    try:
        test_warren_buffett()
        test_ben_graham()
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
