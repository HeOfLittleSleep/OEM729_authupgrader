import sys
import time
import serial
import csv
import subprocess
import json
import os


def get_base_dir():
    """Return the directory containing the EXE (or the script when running normally)."""
    if getattr(sys, "frozen", False):
        # Running as a PyInstaller EXE
        return os.path.dirname(sys.executable)
    else:
        # Running as a normal .py file
        return os.path.dirname(os.path.abspath(__file__))

def sendCmd(serDev, command, sleeptime=0):
	serDev.write(command)
	if sleeptime > 0:
		time.sleep(sleeptime)

def importAuthList():
	# read csv file in here. column 1 is net1, column 2 is net2, column 3 is ip, column 4 is whether or not to reboot tonight
	with open('authcodes.csv', encoding='utf-8-sig', mode ='r') as r:
	#with open('servers-alt.csv', encoding='utf-8-sig', mode ='r') as srvcsv:
		authdict = csv.DictReader(r, delimiter=';')
		return list(authdict)

def versionParser(fser, logIndex):
	# index 3 is the board PSN, 1 is the firmware model
	sendCmd(fser, b'LOG VERSIONA ONCE\r\n', 0.5)
	response = b''  # FIX: Initialize to empty string to prevent UnboundLocalError
	while True:
		chunk = fser.read(fser.in_waiting or 1)
		if not chunk:
			break
		response += chunk
		time.sleep(0.05)

	text = response.decode('ascii', errors='replace')

	for line in text.splitlines():
		if 'GPSCARD' in line.upper():
			# Split on quotes and take the 3rd element (index 3) = second quoted field
			parts = line.split('"')
			if len(parts) >= 4:
				return parts[logIndex].strip()
	return None

def importAuthList():
	with open('authcodes.csv', encoding='utf-8-sig', mode ='r') as f:
		lines = (line for line in f
			if line.strip() and not line.lstrip().startswith('#'))
		authdict = csv.DictReader(lines, delimiter=';')
		return list(authdict)

def RTKPowerControl(operation):
	if operation == "on":
		poweroption = '--poweron'
	elif operation == "off":
		poweroption = '--poweroff'
	elif operation == "cycle":
		poweroption = '--powercycle'
	else:
		sys.exit(f"illegal power control option: {operation}")

	try:
		subprocess.run(
			[
				'sudo',	'/opt/netmon/rtkboard.py',
				str(poweroption)
			],
			text=True,
			timeout=20
		)

	except subprocess.TimeoutExpired:
		sys.exit("error: journalctl timed out")
	except Exception as e:
		sys.exit(f"error: {e}")

if __name__ == "__main__":
	# read config
	base_dir = get_base_dir()
	config_path = os.path.join(base_dir, "config.json")
	with open(config_path) as f:
		config = json.load(f)
	serial_device = config.get("SerialDevice", None)
	auto_power_control = config.get("AutoPowerControl", True)   # defaults to Manual

	if serial_device:
		ttyconfig = serial.Serial(serial_device, timeout=2, baudrate=9600)
	else:
		sys.exit("Serial device config was NONE. Ensure \"SerialDevice\" is set in config.json")

	# if autopower set, power card socket on, wait 60 for it to power up
	if auto_power_control:
		print("turning RTK socket on...")
		#try:
		#	subprocess.run(
		#		[
		#			'sudo',
		#			'/opt/netmon/rtkboard.py', '--poweron'
		#		],
		#		text=True,
		#		timeout=20
		#	)
		#except subprocess.TimeoutExpired:
		#	sys.exit("error: journalctl timed out")
		#except Exception as e:
		#	sys.exit(f"error: {e}")
		RTKPowerControl('on')
	else:
		print("power control is set to manual")

	print("waiting 60 secs for card to power up...")
	time.sleep(60)

	# find current card PSN
	print("getting board PSN...")
	boardPsn = versionParser(ttyconfig, 3)
	if not boardPsn:
		print("PSN read returned NONE, exiting (is the socket powered and serial hooked up?)")
		sys.exit(1)
	else:
		print(f"found board PSN: \"{boardPsn}\"")

	# find auth code and target firmware model for current card PSN
	print("parsing CSV...")
	authlist = importAuthList()
	authcode = next((row['AUTHORIZATION_CODE'] for row in authlist if boardPsn in row['Card_PSN']), None)
	versiontarget = next((row['Model'] for row in authlist if boardPsn in row['Card_PSN']), None)
	if authcode == None:
		sys.exit(f"Board PSN \"{boardPsn}\" not found in auth code list, could not upgrade. Are you sure the list is up to date?")
	else:
		print(f"auth code found: {authcode}")

	# firmware model pre-check
	cardmodelpre = versionParser(ttyconfig, 1)
	if cardmodelpre == "versiontarget":
		sys.exit(f"card already at target firmware model ({versiontarget}), exiting")
	else:
		print(f"card firmware model is {cardmodelpre}, continuing")

	# apply code
	print("applying auth code...")
	sendCmd(ttyconfig, b'AUTH ADD ' + authcode.encode('ASCII') + b'\r\n', 30)

	# check firmware model to verify
	cardmodel = versionParser(ttyconfig, 1)
	if cardmodel == "versiontarget":
		print("card upgrade successful!")
	else:
		print(f"card firmware model does not match target. returned: {cardmodel}")

	# if autopower true, turn RTK socket back off for next card swap
	if auto_power_control:
		print("turning RTK socket off to prepare for card swap...")
		time.sleep(30)
		#try:
		#	subprocess.run(
		#		[
		#			'sudo',
		#			'/opt/netmon/rtkboard.py', '--poweroff'
		#		],
		#		text=True,
		#		timeout=20
		#	)
		#except subprocess.TimeoutExpired:
		#	sys.exit("error: journalctl timed out")
		#except Exception as e:
		#	sys.exit(f"error: {e}")
		RTKPowerControl('off')
		print("socket powered off, swap with next card")
	else:
		print("done, ENSURE SOCKET IS POWERED OFF BEFORE REMOVAL, then swap to next card.")
