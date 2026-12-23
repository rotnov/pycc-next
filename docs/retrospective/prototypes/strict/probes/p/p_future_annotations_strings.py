from __future__ import annotations
class Node:
    def __init__(self, nxt: "Node | None") -> None:
        self.nxt: Node | None = nxt
    def depth(self) -> int:
        return 0 if self.nxt is None else 1 + self.nxt.depth()
