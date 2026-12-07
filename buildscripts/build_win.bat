@echo off
:: uses pyinstalled to create a static binary for use on a windows machine
:: ONLY RUN THIS SCRIPT ON A WINDOWS MACHINE, OR THE RESULTING BINARY WILL NOT WORK ON WINDOWS.

pyinstaller --onefile ..\authupgrade.py -n authupgrade_win.exe

::create authupgrade_win folder if if does not, then copy dist files into it
if not exist "tar\" mkdir authupgrade_win
copy ..\config.json authupgrade_win\
copy ..\authcodes.csv authupgrade_win\
copy dist\authupgrade_win.exe authupgrade_win\

:: create and populate instructions.txt
echo off > authupgrade_win\instructions.txt
ECHO First, attach connect and identify your serial device, and set it in the config file:>>authupgrade_win\instructions.txt
ECHO - open device manager and expand "Ports (COM & LPT)", and look for something like "COM4". that is your serial port>>authupgrade_win\instructions.txt
ECHO - set this port as the serial device in the config like this: "COM4">>authupgrade_win\instructions.txt
ECHO.>>authupgrade_win\instructions.txt
ECHO Next populate "authcodes.csv" with your available auth codes, match the existing format>>authupgrade_win\instructions.txt
ECHO.>>authupgrade_win\instructions.txt
ECHO Now you can simply run the script. After it completes, swap the card with the next one and rerun, repeat for each card>>authupgrade_win\instructions.txt

:: create zip file of the authupgrade_win directory and place it in dist\
powershell -Command "Compress-Archive -Force -Path authupgrade_win\ -DestinationPath dist\authupgrade_win.zip"

:: cleanup, delete authupgrade_win\ directory and contents
RD /S /Q authupgrade_win
pause
