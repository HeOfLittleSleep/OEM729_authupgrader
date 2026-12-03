#!/bin/bash
# uses pyinstalled to create a static binary for use on a linux machine
# ONLY RUN THIS SCRIPT ON A LINUX MACHINE, OR THE RESULTING BINARY WILL NOT WORK ON LINUX.

pyinstaller --onefile ../authupgrade.py -n=authupgrade_linux
