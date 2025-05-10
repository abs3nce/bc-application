"""
Súbor: Agent.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia triedy Agent, ktorá reprezentuje jednotlivých agentov systému.
"""

class Agent:
    def __init__(self, id: str):
        self.id = id

    def __repr__(self):
        return f"{self.id}"

    def __eq__(self, other):
        if isinstance(other, Agent):
            return self.id == other.id
        raise ValueError(f"Cannot compare Agent with {type(other)}")

    def __lt__(self, other):
        if isinstance(other, Agent):
            return self.id < other.id
        raise ValueError(f"Cannot compare Agent with {type(other)}")

    def __le__(self, other):
        if isinstance(other, Agent):
            return self.id <= other.id
        raise ValueError(f"Cannot compare Agent with {type(other)}")

    def __hash__(self):
        return hash(self.id)
