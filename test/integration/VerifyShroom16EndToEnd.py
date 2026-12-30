import sys
from getpass import getpass

from end_to_end_utils import InGameRegisterFile
from end_to_end_utils import InGamePC
from end_to_end_utils import Shroom16GameWorldConnector

if (__name__ == "__main__"):
    if (len(sys.argv) != 4):
        print("Expected usage: python VerifyShroom16EndToEnd <emulator binary file path> <rcon server ip address> <rcon server port>")
        exit()

    emuBinPath = sys.argv[1]
    serverIP = sys.argv[2]
    serverPort = int(sys.argv[3])
    serverPassword = getpass("Password for Minecraft rcon server:")

    gameConnector = Shroom16GameWorldConnector(serverIP, serverPort, serverPassword)
    inGameRegFile = InGameRegisterFile(gameConnector)
    inGamePC = InGamePC(gameConnector)

    for regName in inGameRegFile.registerNameToIndexDict.keys():
        print(regName, inGameRegFile.getRegisterValue(regName))

    print("PC:", inGamePC.getPCValue())
