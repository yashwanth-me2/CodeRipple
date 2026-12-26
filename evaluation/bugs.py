"""Make small bugs in the demo app by fixed rules, so none is picked by hand."""
from pathlib import Path

from engine.parse import PARSER, walk

SWAPS = {">=": ">", ">": ">=", "<=": "<", "<": "<=", "==": "!=", "!=": "==",
         "+": "-", "-": "+", "*": "/", "/": "*", "+=": "-=", "-=": "+="}


def make_bugs(project):
    """One bug for every place in the main code where a rule matches."""
    bugs = []
    for path in sorted(Path(project, "src", "main").rglob("*.java")):
        code = path.read_bytes()
        for node in walk(PARSER.parse(code).root_node):
            change = rule_for(node)
            if change is None:
                continue
            rule, target, new = change
            broken = code[:target.start_byte] + new.encode() + code[target.end_byte:]
            line = target.start_point.row
            bugs.append({
                "id": len(bugs) + 1,
                "rule": rule,
                "class": path.stem,
                "file": path.relative_to(project).as_posix(),
                "line": line + 1,
                "before": code.decode().splitlines()[line].strip(),
                "after": broken.decode().splitlines()[line].strip(),
                "code": broken.decode(),
            })
    return bugs


def rule_for(node):
    """Return (rule name, part of the code to replace, new text), or None."""
    if node.type in ("binary_expression", "assignment_expression"):
        operator = node.child_by_field_name("operator")
        if operator.type in SWAPS:
            return "swap operator", operator, SWAPS[operator.type]
    if node.type == "decimal_integer_literal":
        return "add 1 to a number", node, str(int(node.text.decode().replace("_", "")) + 1)
    if node.type in ("true", "false"):
        return "flip true/false", node, "false" if node.type == "true" else "true"
    if node.type == "expression_statement" and node.children[0].type == "method_invocation":
        return "delete a method call", node, ""
    return None
