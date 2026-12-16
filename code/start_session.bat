@echo off
title Double Tap - workbook (leave this window open)
cd /d C:\IoT\code

echo.
echo  Double Tap - test session
echo  -------------------------
echo  Checking nothing is holding the Pico port (Thonny, MicroPico, stray python)...
powershell -NoProfile -Command "$p = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*Thonny*' -or $_.CommandLine -like '*mpremote*' }; if ($p) { $p | ForEach-Object { Write-Host ('  WARNING: ' + $_.Name + ' (PID ' + $_.ProcessId + ') may hold the Pico port. Close it, or: Stop-Process -Id ' + $_.ProcessId) -ForegroundColor Yellow } } else { Write-Host '  OK - nothing found.' }"
echo.
echo  Workbook builder starting. The workbook opens in your browser and refreshes itself.
echo  Run tests in ANOTHER terminal, e.g.:  py C:\IoT\code\run_test.py label_check
echo.

py build_workbook.py --watch --open

echo.
echo  Builder stopped.
pause
