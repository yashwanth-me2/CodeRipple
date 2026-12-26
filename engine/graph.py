"""Record which method calls which."""
import networkx as nx


def build_graph(classes):
    """Each arrow points from a method to a method it calls."""
    graph = nx.DiGraph()
    for cls in classes.values():
        for method in cls["methods"]:
            graph.add_node(method["name"])
            graph.add_edges_from((method["name"], called) for called in method["calls"])
    return graph
