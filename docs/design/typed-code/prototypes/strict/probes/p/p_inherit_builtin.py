class MyStr(str):
    def shout(self) -> str:
        return self.upper()
class MyDict(dict[str, int]):
    pass
