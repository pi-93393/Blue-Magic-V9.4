@echo off
REM Genere les .exe Windows (a executer sur le PC Windows avec Python installe)
python -m pip install --upgrade pyinstaller || goto :error
pyinstaller --onefile --noconsole --name BlueMagicV94_Simulation ui.py || goto :error
pyinstaller --onefile --console --name BlueMagicV94_Cli cli.py || goto :error
echo.
echo Termine. Les executables sont dans le dossier dist\
pause
exit /b 0
:error
echo Echec de la generation.
pause
exit /b 1
