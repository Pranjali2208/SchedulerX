@echo off
setlocal
cd /d "%~dp0"
echo.
echo SchedulerX - STRICT TWO-EMAIL ACCESS BUILD
echo Project folder: %CD%
echo Allowed user emails:
echo   ankitaa.patil@ritindia.edu
echo   mahadev.dige@ritindia.edu
echo Admin login: admin / admin
echo.
py -m pip install -r requirements.txt
if errorlevel 1 goto failed
py app.py
goto end
:failed
echo.
echo Could not install dependencies. Check Python and internet access.
pause
:end
endlocal
