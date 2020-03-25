class ValueRange:
    def __init__(self):
        self.min = float('inf')
        self.max = float('-inf')

    def add(self, val):
        if val < self.min:
            self.min = val

        if val > self.max:
            self.max = val

    def get(self, val):
        return ((val-self.min) / (self.max - self.min))