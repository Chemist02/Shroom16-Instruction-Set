import sys
import time
import subprocess
from getpass import getpass

from end_to_end_utils import InGameRegisterFile
from end_to_end_utils import InGamePC
from end_to_end_utils import Shroom16GameWorldConnector

POLL_RATE_SECONDS = 1.0

def getEmuPCValue(emuProcess):
    emuProcess.stdin.write(f"pc\n")
    emuProcess.stdin.flush()
    result = emuProcess.stdout.readline().strip().replace(">> ", "")
    print("PC result:", result)
    return int(result)

def getEmuRegValue(emuProcess, regName):
    emuProcess.stdin.write(f"reg {regName}\n")    
    emuProcess.stdin.flush()
    result = emuProcess.stdout.readline().strip().replace(">> ", "")
    print("Reg result:", result)
    return int(result, 16)

def advanceEmuState(emuProcess):
    emuProcess.stdin.write(f"next\n")    
    emuProcess.stdin.flush()
    #read response from Emu and do nothing
    #emuProcess.stdout.readline()

def compareProgramState(emuProcess,  inGameRegFile):
    #Check that PC matches:
    emuPCValue = getEmuPCValue(emuProcess)
    gamePCValue = inGameRegFile.getPCValue()
    if emuPCValue != gamePCValue:
        print(f"ERROR DETECTED! PC has value [{emuPCValue}] in the emulator but value [{gamePCValue}] in game.")
        return -1

    for regName in InGameRegFile.registerNameToIndexDict:
        emuRegValue = getEmuRegValue(emuProcess, regName)
        gameRegValue = inGameRegFile.getRegisterValue(regName)
        if emuRegValue != gameRegValue:
            print(f"ERROR DETECTED! Register {regName} has value [{emuRegValue}] in the emulator but value [{gameRegValue}] in game.")
            return -1
    print("Program States match")
    return gamePCValue

def terminateEmulator():
    print("Terminating emulator")
    emuProcess.terminate()
    emuProcess.wait()
    return true 

if (__name__ == "__main__"):
    if (len(sys.argv) != 5):
        print("Expected usage: python VerifyShroom16EndToEnd <emulator binary file path> <program binary path> <rcon server ip address> <rcon server port>")
        exit()

    emuBinPath = sys.argv[1]
    programBinPath = sys.argv[2]
    serverIP = sys.argv[3]
    serverPort = int(sys.argv[4])
    serverPassword = getpass("Password for Minecraft rcon server:")

    emuProcess = subprocess.Popen(
        [
            emuBinPath,
            programBinPath,
            "-b",
            "-n"
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    #read intro line telling user about the help function
    emuProcess.stdout.readline()
    gameConnector = Shroom16GameWorldConnector(serverIP, serverPort, serverPassword)
    inGameRegFile = InGameRegisterFile(gameConnector)
    inGamePC = InGamePC(gameConnector)

    print("Initial game state:")
    for regName in inGameRegFile.registerNameToIndexDict.keys():
        print(regName, inGameRegFile.getRegisterValue(regName))

    pcValue = inGamePC.getPCValue()
    print("PC:", pcValue)
    
    #Here, we should start up the emulator in debug mode and check that the initial state in the emulator matches the current state of the register file
    #If not, print a message explaining the difference and exit
    emuProcess = subprocess.Popen(
        [
            emuBinPath,
            programBinPath,
            "-b",
            "-n"
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    if compareProgramState(emuProcess, inGameRegFile) == -1:
        print(f"Initial states don't match. Reset your register file and reset PC and try again")
        terminateEmulator(emuProcess)
        sys.exit()

    while True:
        print("Polling PC status")
        currPC = inGamePC.getPCValue()
        if (currPC != pcValue)
            print("PC change detected, snapshotting:")
            time.sleep(0.5) #wait for PC value to stabilize, in case we caught it in the middle of updating
            currPC = compareProgramState(emuProcess, inGameRegFile):
            if currPC == -1:
                terminateEmulator(emuProcess)
                sys.exit()
            advanceEmuState(emuProcess)


        #check if the emulator has reached end and therefore exited. if so, we also exit
       time.sleep(1)
