from rcon.source import Client

class Shroom16GameWorldConnector:
    def __init__(self, rconServerIP, rconServerPort, rconServerPassword):
        self.rconClient = Client(rconServerIP, rconServerPort, passwd=rconServerPassword)
        self.rconClient.connect()
        self.rconClient.login(rconServerPassword)

    def __del__(self):
        self.rconClient.close()

    def getRedstoneTorchState(self, x, y, z):
        # All SR latches in game computer use wall torches, so we don't check for non wall torches to save commands
        isLitTorch = self.rconClient.run(f"execute if block {x} {y} {z} minecraft:redstone_wall_torch[lit=true]") == "Test passed"
        isOffTorch = not(isLitTorch) and (self.rconClient.run(f"execute if block {x} {y} {z} minecraft:redstone_wall_torch[lit=false]") == "Test passed")

        assert(not(isLitTorch or isOffTorch), "Error: location", x, y, z, "is not a redstone wall torch!")

        return isLitTorch

    def getCurrentGameTimeInTicks(self):
        response = self.rconClient.run("time query gametime")
        return int(response)
