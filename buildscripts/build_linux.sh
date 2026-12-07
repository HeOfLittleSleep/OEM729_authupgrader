#!/bin/bash
# uses pyinstalled to create a static binary for use on a linux machine
# ONLY RUN THIS SCRIPT ON A LINUX MACHINE, OR THE RESULTING BINARY WILL NOT WORK ON LINUX.

pyinstaller --onefile ../authupgrade.py -n=authupgrade_linux

# create authupgrade_win folder if if does not, then copy dist files into it
mkdir -p authupgrade_linux
cp ../config.json authupgrade_linux/
cp ../authcodes.csv authupgrade_linux/
cp dist/authupgrade_linux authupgrade_linux/

# create and populate instructions file
touch authupgrade_linux/instructions.txt
echo "First, attach connect and identify your serial device, and set it in the config file:" >> authupgrade_linux/instructions.txt
echo "- connect serial adapter to your device" >> authupgrade_linux/instructions.txt
echo "- identify you serial device. It's usually something like \"ttyUSB0\", or \"ttyACM0\"" >> authupgrade_linux/instructions.txt
echo "  - list matching devices:  ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null" >> authupgrade_linux/instructions.txt
echo "  - tail dmesg to check recent device changes:  dmesg | tail -20" >> authupgrade_linux/instructions.txt
echo "  - set serial device in config file, eg:  \"/dev/ttyUSB0\" >> authupgrade_linux/instructions.txt" >> authupgrade_linux/instructions.txt
echo "" >> authupgrade_linux/instructions.txt
echo "Next populate \"authcodes.csv\" with your available auth codes, match the existing format" >> authupgrade_linux/instructions.txt
echo "" >> authupgrade_linux/instructions.txt
echo "Now you can run the script with \"./authupgrade_linux\". After it completes swap the card with the next one and rerun, repeat for each card" >> authupgrade_linux/instructions.txt

# create zip file of the authupgrade_win directory and place it in dist\
tar -czvf dist/authupgrade_linux.tar.gz authupgrade_linux/

# cleanup, delete authupgrade_win\ directory and contents
rm -r authupgrade_linux
printf '%s' "Press any key to continue..."; IFS= read -r <"/dev/tty"
