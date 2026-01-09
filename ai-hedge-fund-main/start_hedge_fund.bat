@echo off
echo ============================================
echo      AI Hedge Fund - Starting Simulation
echo ============================================
echo.
echo Installing dependencies...
call poetry install
if %ERRORLEVEL% NEQ 0 (
    echo Error installing dependencies.
    pause
    exit /b %ERRORLEVEL%
)
echo.
echo Running AI Hedge Fund for tickers: AAPL, MSFT, NVDA
echo This may take a few moments to initialize...
echo.
call poetry run python src/main.py --ticker AAPL,MSFT,NVDA --show-reasoning
echo.
echo ============================================
echo      Simulation Completed
echo ============================================
pause
