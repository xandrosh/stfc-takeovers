ALLOWED_PRIMACY = ["1", "2", "3"]

class Rank:
    def __init__(self, input) -> None:
        input = str(input)
        input = input.strip()
        input = input.replace('*', '')
        assert input in ALLOWED_PRIMACY

        self.primacy = input