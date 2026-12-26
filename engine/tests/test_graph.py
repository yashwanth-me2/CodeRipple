import unittest

from engine.graph import build_graph
from engine.parse import parse_project
from engine.tests.helpers import make_project


class GraphTest(unittest.TestCase):
    def test_arrow_points_from_caller_to_called(self):
        project = make_project(self, {"A.java": "class A {\n  void one() { two(); }\n  void two() {}\n}\n"})
        graph = build_graph(parse_project(project))
        self.assertEqual([("A.one", "A.two")], list(graph.edges))


if __name__ == "__main__":
    unittest.main()
