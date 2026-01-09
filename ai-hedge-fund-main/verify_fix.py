
import sys
import os

sys.path.append(os.getcwd())

try:
    from src.agents.warren_buffett import analyze_pricing_power
    from src.agents.ben_graham import analyze_earnings_stability
    from src.data.models import LineItem

    print("Verifying functions...")

    # Test analyze_pricing_power (should accept 1 arg)
    analyze_pricing_power([])
    print("analyze_pricing_power: OK")

    # Test analyze_earnings_stability (should accept 1 arg)
    analyze_earnings_stability([])
    print("analyze_earnings_stability: OK")

    print("Verification Passed")
except Exception as e:
    print(f"Verification Failed: {e}")
    sys.exit(1)
