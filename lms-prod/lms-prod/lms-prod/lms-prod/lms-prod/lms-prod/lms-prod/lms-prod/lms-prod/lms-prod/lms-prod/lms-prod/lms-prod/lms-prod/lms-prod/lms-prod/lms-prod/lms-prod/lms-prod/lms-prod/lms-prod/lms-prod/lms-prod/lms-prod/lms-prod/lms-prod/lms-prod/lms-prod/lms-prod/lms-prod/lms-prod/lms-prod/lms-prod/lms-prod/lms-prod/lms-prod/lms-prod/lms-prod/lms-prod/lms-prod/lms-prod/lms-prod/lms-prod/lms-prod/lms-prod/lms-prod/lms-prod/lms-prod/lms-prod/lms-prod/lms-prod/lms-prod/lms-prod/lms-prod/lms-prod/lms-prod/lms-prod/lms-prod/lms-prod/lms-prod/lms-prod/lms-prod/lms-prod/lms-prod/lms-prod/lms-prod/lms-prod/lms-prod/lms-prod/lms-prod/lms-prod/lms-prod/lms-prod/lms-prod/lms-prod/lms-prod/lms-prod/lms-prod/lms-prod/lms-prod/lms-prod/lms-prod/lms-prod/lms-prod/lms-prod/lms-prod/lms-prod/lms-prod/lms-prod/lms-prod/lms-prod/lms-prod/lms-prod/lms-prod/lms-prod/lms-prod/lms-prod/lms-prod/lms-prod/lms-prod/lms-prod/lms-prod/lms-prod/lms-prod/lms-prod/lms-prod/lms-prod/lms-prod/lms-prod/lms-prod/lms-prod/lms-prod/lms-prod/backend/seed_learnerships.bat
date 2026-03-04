@echo off
REM Seed Technical AI Learnership Programmes (Windows)

echo ======================================
echo Seeding Learnership Programmes...
echo ======================================

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else if exist ..\venv\Scripts\activate.bat (
    call ..\venv\Scripts\activate.bat
)

REM Run the management command
python manage.py seed_learnerships

echo.
echo ======================================
echo Seeding complete!
echo ======================================
pause
