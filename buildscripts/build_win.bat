@echo off
:: uses pyinstalled to create a static binary for use on a windows machine
:: ONLY RUN THIS SCRIPT ON A WINDOWS MACHINE, OR THE RESULTING BINARY WILL NOT WORK ON WINDOWS.



pyinstaller --onefile ..\authupgrade.py -n authupgrade_win.exe

::create authupgrade_win folder if if does not, then copy dist files into it
if not exist "tar\" mkdir authupgrade_win
copy ..\config.json authupgrade_win\
copy ..\authcodes.csv authupgrade_win\
copy dist\authupgrade_win.exe authupgrade_win\

:: create zip file of the authupgrade_win directory and place it in dist\
powershell -Command "Compress-Archive -Path authupgrade_win\ -DestinationPath dist\authupgrade_win.zip"

:: cleanup, delete authupgrade_win\ directory and contents
RD authupgrade_win
