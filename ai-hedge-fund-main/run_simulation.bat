@echo off
echo Starting AI Hedge Fund Simulation...
echo Tickers: AAPL, MSFT, NVDA
echo.
poetry run python src/main.py --ticker AAPL,MSFT,NVDA --show-reasoning
echo.
echo Simulation Complete.
pause
