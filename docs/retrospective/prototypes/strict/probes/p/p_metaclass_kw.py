import abc
class B(metaclass=abc.ABCMeta):
    @abc.abstractmethod
    def v(self) -> int: ...
