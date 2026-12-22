from typing import Final

TOML_WS: Final[frozenset[str]] = frozenset(" \t")
BARE_KEY_CHARS: Final[frozenset[str]] = frozenset(
    "abcdefghijklmnopqrstuvwxyz" "ABCDEFGHIJKLMNOPQRSTUVWXYZ" "0123456789" "-_"
)
ILLEGAL: Final[frozenset[str]] = frozenset("\x00\x01\x02\x7f")


def _skip_chars(src: str, pos: int, chars: frozenset[str]) -> int:
    try:
        while src[pos] in chars:
            pos += 1
    except IndexError:
        pass
    return pos


def _skip_until(src: str, pos: int, expect: str, error_on: frozenset[str]) -> int:
    try:
        new_pos = src.index(expect, pos)
    except ValueError:
        new_pos = len(src)
    if not error_on.isdisjoint(src[pos:new_pos]):
        raise ValueError("illegal")
    return new_pos


def _skip_comment(src: str, pos: int) -> int:
    try:
        char: str = src[pos]
    except IndexError:
        char = ""
    if char == "#":
        return _skip_until(src, pos + 1, "\n", ILLEGAL)
    return pos


def _parse_key_part(src: str, pos: int) -> tuple[int, str]:
    try:
        char: str = src[pos]
    except IndexError:
        char = ""
    if char in BARE_KEY_CHARS:
        start_pos = pos
        pos = _skip_chars(src, pos, BARE_KEY_CHARS)
        return pos, src[start_pos:pos]
    raise ValueError("Invalid initial character for a key part")


def _parse_key(src: str, pos: int) -> tuple[int, tuple[str, ...]]:
    pos, key_part = _parse_key_part(src, pos)
    key: tuple[str, ...] = (key_part,)
    pos = _skip_chars(src, pos, TOML_WS)
    while True:
        try:
            char: str = src[pos]
        except IndexError:
            char = ""
        if char != ".":
            return pos, key
        pos += 1
        pos = _skip_chars(src, pos, TOML_WS)
        pos, key_part = _parse_key_part(src, pos)
        key += (key_part,)
        pos = _skip_chars(src, pos, TOML_WS)


def _parse_value(src: str, pos: int) -> tuple[int, str]:
    try:
        char: str = src[pos]
    except IndexError:
        char = ""
    if char == '"':
        if src.startswith('"""', pos):
            raise ValueError("multiline")
        start = pos + 1
        end = _skip_until(src, start, '"', ILLEGAL)
        return end + 1, src[start:end]
    if char == "t":
        if src.startswith("true", pos):
            return pos + 4, "true"
    if char == "f":
        if src.startswith("false", pos):
            return pos + 5, "false"
    start = pos
    pos = _skip_chars(src, pos, BARE_KEY_CHARS)
    if pos == start:
        raise ValueError("Invalid value")
    return pos, src[start:pos]


def _parse_key_value_pair(src: str, pos: int) -> tuple[int, tuple[str, ...], str]:
    pos, key = _parse_key(src, pos)
    try:
        char: str = src[pos]
    except IndexError:
        char = ""
    if char != "=":
        raise ValueError("Expected '='")
    pos += 1
    pos = _skip_chars(src, pos, TOML_WS)
    pos, value = _parse_value(src, pos)
    return pos, key, value


def loads(src: str) -> int:
    pos = 0
    out: dict[str, str] = {}
    while True:
        pos = _skip_chars(src, pos, TOML_WS)
        try:
            char = src[pos]
        except IndexError:
            break
        if char == "\n":
            pos += 1
            continue
        if char in BARE_KEY_CHARS:
            pos, key, value = _parse_key_value_pair(src, pos)
            out[key[-1]] = value
            pos = _skip_chars(src, pos, TOML_WS)
        elif char != "#":
            raise ValueError("Invalid statement")
        pos = _skip_comment(src, pos)
        try:
            char = src[pos]
        except IndexError:
            break
        if char != "\n":
            raise ValueError("Expected newline")
        pos += 1
    return len(out)
