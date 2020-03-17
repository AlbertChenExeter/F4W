import time

class Timer:

    def __init__(self):
        self.values = [0] * 60
        self.index = 0
        self.startTime = 0

    def add(self, val):
        self.values[self.index] = val
        self.index = (self.index+1)% len(self.values);
    

    def start(self):
        self.startTime = time.time()
    

    def addFrame(self):
        self.add(time.time() - self.startTime);
        self.start();
    

    def get(self):
        sum = 0;
        for i in range(0,len(self.values)):
            sum += self.values[i];

        return sum / len(self.values);