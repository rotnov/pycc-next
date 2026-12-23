class Lexer:
    def __init__(self, src: str) -> None:
        self.src = src
        self.pos = 0

    def next_word(self) -> str:
        n = len(self.src)
        while self.pos < n and self.src[self.pos] == " ":
            self.pos += 1
        start = self.pos
        while self.pos < n and self.src[self.pos] != " ":
            self.pos += 1
        return self.src[start:self.pos]

    def count(self) -> int:
        k = 0
        while self.next_word() != "":
            k += 1
        return k

def count_words(src: str) -> int:
    return Lexer(src).count()
