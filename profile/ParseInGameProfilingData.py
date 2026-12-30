import sys

# Extracts instruction name from 
def getInstrNameFromLine(line):
    assert("running" in line)
    splitLine = line.split()
    return splitLine[len(splitLine) - 1]

if (__name__ == "__main__"):
    if (len(sys.argv) < 2):
        print("Usage:", "python ParseInGameProfilingData.py <filename>")
        exit()

    rawDataFile = open(sys.argv[1])

    # Constants
    gameTicksPerClockTick = 6

    # The last instruction we saw that started running
    currInstr = ""
    clockTickCount = 0
    # Keep track of clock ticks until ALU output stabilizes
    clockTickCountOfLastALUMessage = 0
    clockTickCountOfLastMemIn = 0
    clockTickCountOfLastRegIn = 0
    currInstr = ""
    for line in rawDataFile:
        line = line.strip()
        
        if ("updating pc" in line):
            firstEncounter = currInstr == ""
            # If this is first instr encounter, just intiialize the last instr we saw and move on.
            assert(not(firstEncounter))

            # Calculate and print profiling data
            aluLenInTicks = gameTicksPerClockTick * clockTickCountOfLastALUMessage
            aluLenInFullRepeaters = aluLenInTicks / 8
            realTimeALU = aluLenInTicks / 20

            memInLenInTicks = gameTicksPerClockTick * clockTickCountOfLastMemIn
            memInLenInFullRepeaters = memInLenInTicks / 8
            realTimeMemIn = memInLenInTicks / 20

            regInLenInTicks = gameTicksPerClockTick * clockTickCountOfLastRegIn
            regInLenInFullRepeaters = regInLenInTicks / 8
            realTimeRegIn = regInLenInTicks / 20
            print("=====================")
            print("Instruction", currInstr, ":")
            print("ALU info:", "done game ticks", aluLenInTicks, "; full repeater ticks", aluLenInFullRepeaters, "; real time", realTimeALU)
            print("Mem in info:", "done game ticks", memInLenInTicks, "; full repeater ticks", memInLenInFullRepeaters, "; real time", realTimeMemIn)
            print("Reg in info:", "done game ticks", regInLenInTicks, "; full repeater ticks", regInLenInFullRepeaters, "; real time", realTimeRegIn)
            clockTickCount = 0
            clockTickCountOfLastALUMessage = 0
            clockTickCountOfLastMemIn = 0
            clockTickCountOfLastRegIn = 0

        if ("running" in line):
            firstEncounter = currInstr == ""
            if (firstEncounter):
                clockTickCount = 0
                clockTickCountOfLastALUMessage = 0
                clockTickCountOfLastMemIn = 0
                clockTickCountOfLastRegIn = 0
            currInstr = getInstrNameFromLine(line)
            continue

        if ("<profile clock tick>" in line):
            clockTickCount += 1
            continue

        if ("ALU output changed" in line):
            clockTickCountOfLastALUMessage = clockTickCount

        if ("mem in changed" in line):
            clockTickCountOfLastMemIn = clockTickCount

        if ("reg file input line changed" in line):
            clockTickCountOfLastRegIn = clockTickCount
