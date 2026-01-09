
import pytest
from src.agents.warren_buffett import (
    analyze_fundamentals,
    analyze_consistency,
    analyze_moat,
    analyze_management_quality,
    analyze_pricing_power,
    analyze_book_value_growth,
    calculate_intrinsic_value,
    calculate_owner_earnings,
)
from src.data.models import FinancialMetrics, LineItem

@pytest.fixture
def mock_financial_metrics():
    return [
        FinancialMetrics(
            ticker="TEST",
            report_period="2023-12-31",
            period="ttm",
            currency="USD",
            return_on_equity=0.20,
            debt_to_equity=0.4,
            operating_margin=0.18,
            current_ratio=2.0,
            market_cap=1000000.0,
            enterprise_value=None,
            price_to_earnings_ratio=None,
            price_to_book_ratio=None,
            price_to_sales_ratio=None,
            enterprise_value_to_ebitda_ratio=None,
            enterprise_value_to_revenue_ratio=None,
            free_cash_flow_yield=None,
            peg_ratio=None,
            gross_margin=None,
            net_margin=None,
            return_on_assets=None,
            return_on_invested_capital=0.18,
            asset_turnover=None,
            inventory_turnover=None,
            receivables_turnover=None,
            days_sales_outstanding=None,
            operating_cycle=None,
            working_capital_turnover=None,
            quick_ratio=None,
            cash_ratio=None,
            operating_cash_flow_ratio=None,
            debt_to_assets=None,
            interest_coverage=None,
            revenue_growth=None,
            earnings_growth=None,
            book_value_growth=None,
            earnings_per_share_growth=None,
            free_cash_flow_growth=None,
            operating_income_growth=None,
            ebitda_growth=None,
            payout_ratio=None,
            earnings_per_share=None,
            book_value_per_share=None,
            free_cash_flow_per_share=None,
        )
    ]

@pytest.fixture
def mock_line_items_growth():
    """Create a list of line items showing growth."""
    items = []
    # 5 years of data, newest first
    for i in range(5):
        year = 2023 - i
        # Growing earnings: 100, 90, 80, 70, 60
        net_income = 100 - (i * 10)
        items.append(LineItem(
            ticker="TEST",
            report_period=f"{year}-12-31",
            period="ttm",
            currency="USD",
            net_income=net_income,
            depreciation_and_amortization=10,
            capital_expenditure=-10,
            outstanding_shares=1000,
            total_assets=1000,
            total_liabilities=500,
            shareholders_equity=500 + (i * 10), # Growing book value
            dividends_and_other_cash_distributions=-5,
            issuance_or_purchase_of_equity_shares=-2, # Buybacks
            gross_profit=200,
            revenue=500,
            free_cash_flow=50,
            gross_margin=0.4 + (0.01 * (4-i)) # Growing margins: 0.44, 0.43, ...
        ))
    return items

def test_analyze_fundamentals_strong(mock_financial_metrics):
    result = analyze_fundamentals(mock_financial_metrics)
    # Score should be:
    # ROE > 0.15 (+2)
    # Debt/Equity < 0.5 (+2)
    # Operating Margin > 0.15 (+2)
    # Current Ratio > 1.5 (+1)
    # Total = 7
    assert result["score"] == 7
    assert "Strong ROE" in result["details"]

def test_analyze_fundamentals_weak():
    metrics = [
        FinancialMetrics(
            ticker="TEST",
            report_period="2023-12-31",
            period="ttm",
            currency="USD",
            return_on_equity=0.05,
            debt_to_equity=1.0,
            operating_margin=0.05,
            current_ratio=1.0,
            market_cap=None,
            enterprise_value=None,
            price_to_earnings_ratio=None,
            price_to_book_ratio=None,
            price_to_sales_ratio=None,
            enterprise_value_to_ebitda_ratio=None,
            enterprise_value_to_revenue_ratio=None,
            free_cash_flow_yield=None,
            peg_ratio=None,
            gross_margin=None,
            net_margin=None,
            return_on_assets=None,
            return_on_invested_capital=None,
            asset_turnover=None,
            inventory_turnover=None,
            receivables_turnover=None,
            days_sales_outstanding=None,
            operating_cycle=None,
            working_capital_turnover=None,
            quick_ratio=None,
            cash_ratio=None,
            operating_cash_flow_ratio=None,
            debt_to_assets=None,
            interest_coverage=None,
            revenue_growth=None,
            earnings_growth=None,
            book_value_growth=None,
            earnings_per_share_growth=None,
            free_cash_flow_growth=None,
            operating_income_growth=None,
            ebitda_growth=None,
            payout_ratio=None,
            earnings_per_share=None,
            book_value_per_share=None,
            free_cash_flow_per_share=None,
        )
    ]
    result = analyze_fundamentals(metrics)
    assert result["score"] == 0
    assert "Weak ROE" in result["details"]

def test_analyze_consistency_growth(mock_line_items_growth):
    result = analyze_consistency(mock_line_items_growth)
    # Should detect growth
    assert result["score"] == 3
    assert "Consistent earnings growth" in result["details"]

def test_analyze_consistency_insufficient():
    result = analyze_consistency([])
    assert result["score"] == 0
    assert "Insufficient" in result["details"]

def test_analyze_management_quality(mock_line_items_growth):
    result = analyze_management_quality(mock_line_items_growth)
    # Buybacks (-2) -> +1
    # Dividends (-5) -> +1
    # Total = 2
    assert result["score"] == 2
    assert "repurchasing shares" in result["details"]
    assert "paying dividends" in result["details"]

def test_analyze_book_value_growth(mock_line_items_growth):
    # Update mock to have clear BV growth
    # Items are new to old.
    items = []
    for i in range(5):
        # 0 (New): 100
        # 1: 90
        # ...
        equity = 100 - (i * 10) 
        items.append(LineItem(
            ticker="TEST",
            report_period=f"202{4-i}-12-31",
            period="ttm",
            currency="USD",
            shareholders_equity=equity,
            outstanding_shares=10
        ))
    
    # BVPS: 10, 9, 8, 7, 6. Consistent growth.
    
    result = analyze_book_value_growth(items)
    # Growth rate: pure consistency.
    # 10 > 9, 9 > 8, etc. 4 comparisons. 4/4 = 1.0
    # Score += 3
    # CAGR: (10/6)^(1/4) - 1 ~ 13.6% -> +1 (Good)
    # Total 4
    assert result["score"] >= 3
    assert "Consistent book value" in result["details"]

def test_calculate_owner_earnings(mock_line_items_growth):
    result = calculate_owner_earnings(mock_line_items_growth)
    # Net income 100
    # Dep: 10
    # Capex: -10
    # Maint Capex est: max(0.85*10, 10, avg_ratio...) -> likely 10.
    # WC change: need checked.
    # Owner earnings around 100 + 10 - 10 = 100.
    assert result["owner_earnings"] is not None
    assert result["owner_earnings"] > 80 # Approximation

def test_calculate_intrinsic_value(mock_line_items_growth):
    result = calculate_intrinsic_value(mock_line_items_growth)
    assert result["intrinsic_value"] is not None
    assert result["intrinsic_value"] > 0

def test_analyze_moat():
    # Needs at least 5 metrics
    metrics = []
    for i in range(5):
        m = FinancialMetrics(
            ticker="TEST",
            report_period=f"202{4-i}",
            period="ttm",
            currency="USD",
            return_on_equity=0.20, # Consistent high ROE (>0.15)
            operating_margin=0.25, # Consistent high margin (>0.2)
            asset_turnover=1.5,    # > 1.0
            debt_to_equity=0.1
        )
        metrics.append(m)
    
    result = analyze_moat(metrics)
    # ROE consistency: 5/5 > 0.15 -> +2
    # Margin stability: avg > 0.2 and stable -> +1
    # Asset turnover: 1.5 > 1.0 -> +1
    # Stability score: variance low -> +1
    # Total 5 (max)
    assert result["score"] == 5
    assert "Excellent ROE consistency" in result["details"]

def test_analyze_pricing_power(mock_line_items_growth):
    # mock_line_items_growth has growing margins (0.44, 0.43, ...)
    # 0.44 > 0.43 (Recent > Older)
    # Avg margin > 0.4 -> +2 (Consistently high)
    # Trend: 0.44 vs 0.43 (gap 0.01) -> maybe +1 or +2.
    
    result = analyze_pricing_power(mock_line_items_growth)
    assert result["score"] >= 3
    assert "gross margins" in result["details"]
