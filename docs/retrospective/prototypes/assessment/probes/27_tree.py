from __future__ import annotations
from dataclasses import dataclass, field

@dataclass
class Node:
    val: int
    left: Node | None = None
    right: Node | None = None
    kids: list[Node] = field(default_factory=list)

def insert(root: Node | None, v: int) -> Node:
    if root is None:
        return Node(v)
    if v < root.val:
        root.left = insert(root.left, v)
    else:
        root.right = insert(root.right, v)
    return root

def inorder(n: Node | None, out: list[int]) -> None:
    if n is None:
        return
    inorder(n.left, out)
    out.append(n.val)
    inorder(n.right, out)

def depth(n: Node | None) -> int:
    return 0 if n is None else 1 + max(depth(n.left), depth(n.right))

def main() -> None:
    root: Node | None = None
    for v in [5, 2, 8, 1, 9, 3]:
        root = insert(root, v)
    out: list[int] = []
    inorder(root, out)
    print(out, depth(root))
    assert root is not None
    root.kids.append(Node(7))
    print(root.kids[0].val, root.left.val if root.left else None)

main()
