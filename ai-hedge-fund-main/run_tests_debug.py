
import pytest
import sys

print("Starting tests...")
exit_code = pytest.main(["-v", "tests/agents"])
print(f"Tests finished with exit code {exit_code}")
sys.exit(exit_code)
