#!/bin/bash
# uses pyinstalled to create a static binary for use on a linux machine
# ONLY RUN THIS SCRIPT ON A LINUX MACHINE, OR THE RESULTING BINARY WILL NOT WORK ON LINUX.

pyinstaller --onefile ../authupgrade.py -n=authupgrade_linux

# create authupgrade_win folder if if does not, then copy dist files into it
mkdir -p authupgrade_linux
cp ../config.json authupgrade_linux/
cp ../authcodes.csv authupgrade_linux/
cp dist/authupgrade_linux authupgrade_linux/

# create zip file of the authupgrade_win directory and place it in dist\
tar -czvf dist/authupgrade_linux.tar.gz authupgrade_linux/

# cleanup, delete authupgrade_win\ directory and contents
rm -r authupgrade_linux
