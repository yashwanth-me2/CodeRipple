"""Read the Java files and list the classes, methods, tests and calls."""
from pathlib import Path

import tree_sitter_java
from tree_sitter import Language, Parser

PARSER = Parser(Language(tree_sitter_java.language()))
METHOD_NODES = ("method_declaration", "constructor_declaration")


def parse_project(root):
    """Return {class name: class} for every Java file under root/src."""
    classes = {}
    for path in sorted(Path(root, "src").rglob("*.java")):
        tree = PARSER.parse(path.read_bytes())
        for node in tree.root_node.children:
            if node.type == "class_declaration":
                cls = read_class(node, path.relative_to(root).as_posix())
                classes[cls["name"]] = cls

    # Calls are linked only now, because that needs every class to be known.
    return_types = {m["name"]: m["return_type"] for c in classes.values() for m in c["methods"]}
    for cls in classes.values():
        for method in cls["methods"]:
            method["calls"] = find_calls(method, cls, classes, return_types)
    return classes


def read_class(node, file):
    name = text(node.child_by_field_name("name"))
    body = node.child_by_field_name("body")
    fields, field_nodes, methods = {}, [], []
    for child in body.children:
        if child.type == "field_declaration":
            field_nodes.append(child)
            fields.update(declared_variables(child))
        elif child.type in METHOD_NODES:
            methods.append(read_method(child, name))

    # Fields of a test class are set up before every test, so they are treated
    # like a @BeforeEach method.
    if any(m["test"] for m in methods):
        methods.append(new_method(f"{name}.<fields>", field_nodes, setup=True))

    return {"name": name, "file": file, "fields": fields, "methods": methods,
            "start": node.start_point.row + 1, "end": node.end_point.row + 1}


def read_method(node, class_name):
    annotations = annotation_names(node)
    method = new_method(
        f"{class_name}.{text(node.child_by_field_name('name'))}",
        [node],
        test="Test" in annotations,
        setup="BeforeEach" in annotations,
    )
    method["start"] = node.start_point.row + 1
    method["end"] = node.end_point.row + 1
    method["return_type"] = type_name(node.child_by_field_name("type"))
    return method


def new_method(name, nodes, test=False, setup=False):
    # start 0 and end -1 mean "covers no lines".
    return {"name": name, "nodes": nodes, "test": test, "setup": setup,
            "start": 0, "end": -1, "return_type": None}


def find_calls(method, cls, classes, return_types):
    variables = dict(cls["fields"])
    nodes = [node for top in method["nodes"] for node in walk(top)]
    for node in nodes:
        if node.type in ("formal_parameter", "enhanced_for_statement"):
            variables[text(node.child_by_field_name("name"))] = type_name(node.child_by_field_name("type"))
        elif node.type == "local_variable_declaration":
            variables.update(declared_variables(node))

    def type_of(expr):
        """Work out which class an expression belongs to, or None."""
        if expr is None or expr.type == "this":
            return cls["name"]
        if expr.type == "identifier":
            name = text(expr)
            return variables.get(name, name if name in classes else None)
        if expr.type == "field_access":
            return cls["fields"].get(text(expr.child_by_field_name("field")))
        if expr.type == "object_creation_expression":
            return type_name(expr.child_by_field_name("type"))
        if expr.type == "method_invocation":
            owner = type_of(expr.child_by_field_name("object"))
            return return_types.get(f"{owner}.{text(expr.child_by_field_name('name'))}")
        if expr.type == "parenthesized_expression":
            return type_of(expr.named_children[0])
        return None

    calls = set()
    for node in nodes:
        if node.type == "method_invocation":
            owner = type_of(node.child_by_field_name("object"))
            calls.add(f"{owner}.{text(node.child_by_field_name('name'))}")
        elif node.type == "object_creation_expression":
            created = type_name(node.child_by_field_name("type"))
            calls.add(f"{created}.{created}")
    # Calls into Java or JUnit are dropped: only our own methods matter.
    return calls & return_types.keys()


def declared_variables(node):
    declared = type_name(node.child_by_field_name("type"))
    variables = {}
    for child in node.children:
        if child.type == "variable_declarator":
            value = child.child_by_field_name("value")
            found = declared
            if declared == "var" and value is not None and value.type == "object_creation_expression":
                found = type_name(value.child_by_field_name("type"))
            variables[text(child.child_by_field_name("name"))] = found
    return variables


def annotation_names(node):
    return {
        text(annotation.child_by_field_name("name"))
        for child in node.children if child.type == "modifiers"
        for annotation in child.children if annotation.type.endswith("annotation")
    }


def walk(node):
    yield node
    for child in node.children:
        yield from walk(child)


def type_name(node):
    # "List<Product>" becomes "List".
    return text(node).split("<")[0] if node else None


def text(node):
    return node.text.decode()
