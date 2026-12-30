from .Shroom16GameWorldConnector import Shroom16GameWorldConnector

class InGameRegisterFile:
    def __init__(self, gameWorldConnector):
        self.gameWorldConnector = gameWorldConnector

        self.registerNameToIndexDict = {
            "$0": 0b00000,
            "$zero": 0b00000,
            "$fp": 0b00001,
            "$sp": 0b00010,
            "$ca": 0b00011,
            "$g0": 0b00100,
            "$g1": 0b00101,
            "$g2": 0b00110,
            "$g3": 0b00111,
            "$g4": 0b01000,
            "$g5": 0b01001,
            "$g6": 0b01010,
            "$g7": 0b01011,
            "$g8": 0b01100,
            "$g9": 0b01101,
            "$g10": 0b01110,
            "$g11": 0b01111,
            "$g12": 0b10000,
            "$g13": 0b10001,
            "$g14": 0b10010,
            "$g15": 0b10011,
            "$g16": 0b10100,
            "$g17": 0b10101,
            "$g18": 0b10110,
            "$g19": 0b10111,
            "$g20": 0b11000,
            "$g21": 0b11001,
            "$g22": 0b11010,
            "$g23": 0b11011,
            "$g24": 0b11100,
            "$g25": 0b11101,
            "$g26": 0b11110,
            "$wr": 0b11111            
        }

        # In game constants definition location and structure of reg file; these represent the 
        # location of the least significant bit of the zero register
        self._REG_FILE_START_X = -902
        self._REG_FILE_START_Y = 112
        self._REG_FILE_START_Z = 562

        # Spacing between register bit along each axis. y coord is constant for whole reg file
        self._REG_SPACING_X = 4
        self._REG_SPACING_Z = -6

    def getRegisterValue(self, regName):
        regValue = 0
        regIndex = self.registerNameToIndexDict[regName]

        for bitNum in range(0, 16):
            x = self._REG_FILE_START_X + self._REG_SPACING_X * bitNum
            y = self._REG_FILE_START_Y
            z = self._REG_FILE_START_Z + self._REG_SPACING_Z * regIndex

            regValue |= (1 if self.gameWorldConnector.getRedstoneTorchState(x, y, z) else 0) << bitNum

        if (regValue >= 32768):
            regValue -= 65536

        return regValue
