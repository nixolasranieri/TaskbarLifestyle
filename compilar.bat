@echo off
rem Copia o codigo comum da v5.0.1 (sem altera-la) e gera o .exe da v5.1
cd /d "%~dp0"
set "BASE=..\taskbar_lifestyle_v5_0_1_claude"

for %%F in ("%BASE%\*.py" "%BASE%\icone.ico" "%BASE%\requirements.txt" "%BASE%\personagem.json" "%BASE%\.gitignore") do (
    if not exist "%%~nxF" copy "%%~F" "%%~nxF"
)

if not exist main.py (
    echo ERRO: nao encontrei a pasta %BASE%
    pause
    exit /b 1
)

python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
    echo ERRO: falha ao instalar. Confira se o Python esta no PATH.
    pause
    exit /b 1
)

python -m PyInstaller --noconfirm --clean --onefile --noconsole --name TaskbarLifestyle --icon "%~dp0icone.ico" --distpath . --hidden-import pystray._win32 --exclude-module pynput comercial.py
if errorlevel 1 (
    echo ERRO: a compilacao falhou. Feche o jogo e copie as mensagens acima.
    pause
    exit /b 1
)

echo.
echo Pronto: TaskbarLifestyle.exe foi criado nesta pasta.
pause
