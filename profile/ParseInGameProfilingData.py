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
    for line in rawDataFile:
        line = line.strip()
        
        if ("running" in line):
            # Set last instruction
            firstEncounter = currInstr == ""
            lastInstr = currInstr
            currInstr = getInstrNameFromLine(line)

            # If this is first instr encounter, just intiialize the last instr we saw and move on.
            if (firstEncounter):
                clockTickCount = 0
                clockTickCountOfLastALUMessage = 0
                continue

            # Calculate and print profiling data
            instrLenInTicks = gameTicksPerClockTick * clockTickCountOfLastALUMessage
            instrLenInFullRepeaters = instrLenInTicks / 8
            realTime = instrLenInTicks / 20
            print("Instruction", lastInstr, ":", "ALU done game ticks", instrLenInTicks, "; ALU done full repeater ticks", instrLenInFullRepeaters, "; real time", realTime)
            clockTickCount = 0
            clockTickCountOfLastALUMessage = 0

        if ("<profile clock tick>" in line):
            clockTickCount += 1
            continue

        if ("ALU output changed" in line):
            clockTickCountOfLastALUMessage = clockTickCount

