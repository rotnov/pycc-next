KINDS = (list, tuple)
def f(o: object, t: type[Exception]) -> bool:
    return isinstance(o, KINDS) or issubclass(t, ValueError)
