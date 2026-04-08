@echo off
echo Building Sodigi Image Sorter...
python -m PyInstaller "sodigi_image_sorter.spec" -y
echo.
if exist "dist\Sodigi Image Sorter.exe" (
    echo BUILD OK: dist\Sodigi Image Sorter.exe
) else (
    echo BUILD FAILED
)
pause
