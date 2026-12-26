"""Walk the graph backwards from the changed methods to find what they affect."""
from collections import deque


def trace(graph, changed):
    """Breadth-first search from the changed methods towards their callers.

    Returns {affected method: the method through which it was reached}.
    The changed methods themselves map to None.
    """
    reached = {name: None for name in sorted(changed)}
    queue = deque(reached)
    while queue:
        method = queue.popleft()
        for caller in sorted(graph.predecessors(method)):
            if caller not in reached:  # also stops loops in the graph
                reached[caller] = method
                queue.append(caller)
    return reached


def select_tests(classes, reached):
    tests = []
    for cls in classes.values():
        # If the shared setup is affected, every test that uses it is.
        setup_affected = any(m["setup"] and m["name"] in reached for m in cls["methods"])
        tests += [m["name"] for m in cls["methods"]
                  if m["test"] and (setup_affected or m["name"] in reached)]
    return sorted(tests)
