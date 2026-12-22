import sys
if sys.version_info >= (3, 11):
    X = 1
else:
    X = 2
def f() -> int:
    return X
