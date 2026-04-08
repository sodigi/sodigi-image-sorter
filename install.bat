@echo off
:: Registers "Sodigi Image Sorter" in Windows "Open with" for image files
set "EXE=%~dp0dist\Sodigi Image Sorter.exe"
if not exist "%EXE%" (
    echo ERROR: Build first! Run build.bat
    pause
    exit /b 1
)
echo Registering Sodigi Image Sorter...
reg add "HKCU\Software\Classes\Applications\Sodigi Image Sorter.exe\shell\open\command" /ve /d "\"%EXE%\" \"%%1\"" /f
reg add "HKCU\Software\Classes\Applications\Sodigi Image Sorter.exe\DefaultIcon" /ve /d "\"%EXE%\",0" /f
for %%E in (.jpg .jpeg .png .bmp .gif .webp .tiff .tif .ico .heic) do (
    reg add "HKCU\Software\Classes\%%E\OpenWithProgids" /v "SodigiSorter%%E" /t REG_SZ /d "" /f
    reg add "HKCU\Software\Classes\SodigiSorter%%E\shell\open\command" /ve /d "\"%EXE%\" \"%%1\"" /f
    reg add "HKCU\Software\Classes\SodigiSorter%%E\DefaultIcon" /ve /d "\"%EXE%\",0" /f
)
echo.
echo Done! "Sodigi Image Sorter" now appears in "Open with" for images.
pause
