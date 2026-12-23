import sys
sys.path.insert(0, sys.argv[1])
import k_scalar as m
def t(label, f):
    try: print(label, "->", repr(f()))
    except BaseException as e: print(label, "-> EXC", type(e).__name__, str(e)[:90])
t("collatz_len('7')", lambda: m.collatz_len("7"))
t("collatz_len(7.0)", lambda: m.collatz_len(7.0))
t("collatz_len(True)", lambda: m.collatz_len(True))
t("collatz_len(2**70+1)", lambda: m.collatz_len(2**70+1))
t("mean_sq(4, 1)", lambda: m.mean_sq(4, 1))
t("mean_sq(0, 1.0)", lambda: m.mean_sq(0, 1.0))
t("count_vowels(b'aei')", lambda: m.count_vowels(b"aei"))
t("count_vowels(['a','x'])", lambda: m.count_vowels(["a", "x"]))
class S(str): pass
t("count_vowels(S('aei'))", lambda: m.count_vowels(S("aei")))
t("kw", lambda: m.mean_sq(n=4, scale=1.0))
t("doc/name", lambda: (m.collatz_len.__name__, type(m.collatz_len).__name__))
