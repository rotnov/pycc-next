class AppError(Exception):
    pass

class NotFound(AppError):
    pass

def lookup(d: dict[str, int], k: str) -> int:
    try:
        return d[k]
    except KeyError as e:
        raise NotFound(f"no {k}") from e
    finally:
        print("looked", k)

def main() -> None:
    d = {"a": 1}
    for k in ["a", "b"]:
        try:
            v = lookup(d, k)
        except AppError as e:
            print("app error:", e, type(e).__name__, isinstance(e.__cause__, KeyError))
        else:
            print("ok", v)
        finally:
            print("done", k)
    try:
        [1][5]
    except (IndexError, KeyError) as e:
        print(e)
    try:
        raise RuntimeError("x", 2)
    except RuntimeError as e:
        print(e.args)

main()
