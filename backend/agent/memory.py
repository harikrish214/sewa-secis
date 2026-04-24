class Memory:
    def __init__(self):
        self.history = []

    def store(self, state, action, reward):
        self.history.append((state, action, reward))

    def recent_failures(self):
        return [h for h in self.history if h[2] < 0][-5:]
