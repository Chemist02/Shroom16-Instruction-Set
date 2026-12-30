from .Shroom16GameWorldConnector import Shroom16GameWorldConnector

class InGamePC:
    def __init__(self, gameWorldConnector):
        self.gameWorldConnector = gameWorldConnector

        # In game constants definiting location and structure of program counter; these represent the 
        # location of the least significant bit of the program counter
        self.PC_START_X = -860
        self.PC_START_Y = 81
        self.PC_START_Z = 785

        # Spacing between pc bits
        self._PC_SPACING_X = 2

    def getPCValue(self):
        pcValue = 0

        for bitNum in range(0, 9):
            x = self.PC_START_X + self._PC_SPACING_X * bitNum
            y = self.PC_START_Y
            z = self.PC_START_Z

            pcValue |= (1 if self.gameWorldConnector.getRedstoneTorchState(x, y, z) else 0) << bitNum

        return pcValue

