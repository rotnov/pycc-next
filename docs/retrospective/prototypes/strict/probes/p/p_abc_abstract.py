import abc
class B(abc.ABC):
    @abc.abstractmethod
    def v(self) -> int: ...
class A(B):
    def v(self) -> int:
        return 1
def f(b: B) -> int:
    return b.v()
