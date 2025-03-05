class Agent:
    def __init__(self, id: str):
        self.id = id

    def __repr__(self):
        return f"{self.id}"

    def __eq__(self, other):
        if isinstance(other, Agent):
            return self.id == other.id
        return False

    def __lt__(self, other):
        return self.id < other.id

    def __hash__(self):
        return hash(self.id)  # Ensures consistency in dict keys
