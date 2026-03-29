#!/usr/bin/env python3
"""visitor: Visitor pattern for AST/tree traversal."""
import sys

class Node:
    def accept(self, visitor):
        method = f"visit_{type(self).__name__}"
        return getattr(visitor, method, visitor.generic_visit)(self)

class NumNode(Node):
    def __init__(self, value): self.value = value
class BinOpNode(Node):
    def __init__(self, op, left, right): self.op = op; self.left = left; self.right = right
class UnaryNode(Node):
    def __init__(self, op, operand): self.op = op; self.operand = operand
class VarNode(Node):
    def __init__(self, name): self.name = name

class Visitor:
    def generic_visit(self, node):
        raise NotImplementedError(f"No visitor for {type(node).__name__}")

class Evaluator(Visitor):
    def __init__(self, env=None): self.env = env or {}
    def visit_NumNode(self, node): return node.value
    def visit_BinOpNode(self, node):
        l, r = node.left.accept(self), node.right.accept(self)
        ops = {"+": lambda a,b: a+b, "-": lambda a,b: a-b,
               "*": lambda a,b: a*b, "/": lambda a,b: a/b}
        return ops[node.op](l, r)
    def visit_UnaryNode(self, node):
        v = node.operand.accept(self)
        return -v if node.op == "-" else v
    def visit_VarNode(self, node): return self.env[node.name]

class Printer(Visitor):
    def visit_NumNode(self, node): return str(node.value)
    def visit_BinOpNode(self, node):
        return f"({node.left.accept(self)} {node.op} {node.right.accept(self)})"
    def visit_UnaryNode(self, node):
        return f"({node.op}{node.operand.accept(self)})"
    def visit_VarNode(self, node): return node.name

class Counter(Visitor):
    def __init__(self): self.count = 0
    def visit_NumNode(self, node): self.count += 1
    def visit_BinOpNode(self, node):
        node.left.accept(self); node.right.accept(self); self.count += 1
    def visit_UnaryNode(self, node):
        node.operand.accept(self); self.count += 1
    def visit_VarNode(self, node): self.count += 1

def test():
    # (2 + 3) * x
    tree = BinOpNode("*", BinOpNode("+", NumNode(2), NumNode(3)), VarNode("x"))
    # Evaluate
    ev = Evaluator({"x": 4})
    assert tree.accept(ev) == 20
    # Print
    pr = Printer()
    assert tree.accept(pr) == "((2 + 3) * x)"
    # Count nodes
    ct = Counter()
    tree.accept(ct)
    assert ct.count == 5
    # Unary
    neg = UnaryNode("-", NumNode(5))
    assert neg.accept(Evaluator()) == -5
    assert neg.accept(Printer()) == "(-5)"
    # Nested
    deep = BinOpNode("+", BinOpNode("*", NumNode(2), NumNode(3)),
                     BinOpNode("-", NumNode(10), NumNode(4)))
    assert deep.accept(Evaluator()) == 12
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: visitor.py test")
