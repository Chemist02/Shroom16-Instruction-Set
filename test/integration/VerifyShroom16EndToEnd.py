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
    rawresult = emuProcess.stdout.readline()
    result = rawresult.strip().replace(">> ", "")
    return int(result)

def getEmuRegValue(emuProcess, regName):
    emuProcess.stdin.write(f"reg {regName}\n")    
    emuProcess.stdin.flush()
    result = emuProcess.stdout.readline().strip().replace(">> ", "")
    result = int(result, 16)
    if (result >= 32768):
        result -= 65536
    return result

def advanceEmuState(emuProcess):
    emuProcess.stdin.write(f"next\n")    
    emuProcess.stdin.flush()
    # read response from Emu and do nothing
    # emuProcess.stdout.readline()

def emuProgramIsTerminated(emuProcess):
    emuProcess.stdin.write("isended\n")
    emuProcess.stdin.flush()
    result = emuProcess.stdout.readline().strip().replace(">> ", "")
    return "Program is terminated" in result

def compareProgramState(emuProcess, inGameRegFile, inGamePC):
    # Check that PC matches:
    emuPCValue = getEmuPCValue(emuProcess)
    gamePCValue = inGamePC.getPCValue()
    if emuPCValue != gamePCValue:
        print(f"ERROR DETECTED! PC has value [{emuPCValue}] in the emulator but value [{gamePCValue}] in game.")
        return -1

    for regName in inGameRegFile.registerNameToIndexDict:
        emuRegValue = getEmuRegValue(emuProcess, regName)
        gameRegValue = inGameRegFile.getRegisterValue(regName)
        if emuRegValue != gameRegValue:
            print(f"ERROR DETECTED! Register {regName} has value [{emuRegValue}] in the emulator but value [{gameRegValue}] in game.")
            return -1
    print("Program States match")
    return gamePCValue

def terminateEmulator(emuProcess):
    print("Terminating emulator")
    emuProcess.terminate()
    emuProcess.wait()

if (__name__ == "__main__"):
    if (len(sys.argv) != 5 and len(sys.argv) != 7):
        print("Expected usage: python VerifyShroom16EndToEnd <emulator binary file path> <program binary path> <rcon server ip address> <rcon server port> optional: <-i input file path>")
        exit()

    emuBinPath = sys.argv[1]
    programBinPath = sys.argv[2]
    serverIP = sys.argv[3]
    serverPort = int(sys.argv[4])

    # Optional args
    inputFile = ""
    usingInputFile = False
    if (len(sys.argv) == 7):
        for i in range(5, len(sys.argv)):
            if (sys.argv[i] == '-i'):
                usingInputFile = True
                if (i >= len(sys.argv) - 1):
                    print("-i flag expects to be followed by file name!")
                    exit()
                inputFile = sys.argv[i + 1]

    serverPassword = getpass("Password for Minecraft rcon server:")

    emuProcessArgs = [emuBinPath, programBinPath, "-b", "-n"]
    if (usingInputFile):
        emuProcessArgs.append("-i")
        emuProcessArgs.append(inputFile)

    # Here, we should start up the emulator in debug mode and check that the initial state in the emulator matches the current state of the register file
    # If not, print a message explaining the difference and exit
    emuProcess = subprocess.Popen(
        emuProcessArgs,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    try:
        # read intro line telling user about the help function
        emuProcess.stdout.readline()
        gameConnector = Shroom16GameWorldConnector(serverIP, serverPort, serverPassword)
        inGameRegFile = InGameRegisterFile(gameConnector)
        inGamePC = InGamePC(gameConnector)

        print("Initial game state:")
        for regName in inGameRegFile.registerNameToIndexDict.keys():
            print(regName, inGameRegFile.getRegisterValue(regName))

        # Stablized value of the in game program counter.
        pcValue = inGamePC.getPCValue()
        print("PC:", pcValue)
        
        if compareProgramState(emuProcess, inGameRegFile, inGamePC) == -1:
            print("Initial states don't match. Reset your register file and reset PC and try again")
            raise Exception("Initial state mismatch")
        while True:
            print("Polling PC status")
            # Instantaneous reading of the in game pc value. Tracks when PC starts changing, but might
            # not be stabilized to its final value yet.
            currPC = inGamePC.getPCValue()
            if (currPC != pcValue):
                print("PC change detected, snapshotting:")
                # wait for PC value to stabilize, in case we caught it in the middle of updating
                time.sleep(0.5)
                advanceEmuState(emuProcess)
                # Now that we waited for the next pc value to stabilize, we confirm emu and game match.
                # If they do, update pcValue to the agreed upon value
                pcValue = compareProgramState(emuProcess, inGameRegFile, inGamePC)
                if (pcValue == -1):
                    raise Exception("State mismatch")

                if (emuProgramIsTerminated(emuProcess)):
                    print("Emulator terminated without finding mismatch!")
                    break

            # check if the emulator has reached end and therefore exited. if so, we also exit
            time.sleep(1)
    finally:
        terminateEmulator(emuProcess)
