from abc import ABC, abstractmethod
from collections import defaultdict
from typing import Any


class Graph(ABC):
    """Graph stored as adjacency list.

    A graph data structure represented using an adjacency list, where each node maintains a list of its
    neighboring nodes. This representation is efficient for sparse graphs and allows for quick traversal
    and neighbor lookups. The graph can be directed or undirected, with support for adding edges and
    querying degrees and connectivity. It uses a defaultdict for adjacency and ingress tracking.
    """

    def __init__(self, *edges: tuple):
        """Initializes the graph with optional edges."""
        self.nodes: set = set()
        self.graph: defaultdict = defaultdict(set)
        self.ingress: defaultdict = defaultdict(int)
        for src, dst in edges:
            self.add_edge(src, dst)
            self.nodes.update([src, dst])

    @abstractmethod
    def add_edge(self, src: Any, dst: Any) -> None:
        """Adds an edge from src to dst."""
        raise NotImplementedError

    def get_children(self, src: Any) -> list[Any]:
        """Returns the sorted list of children (neighbors) for the given node."""
        return sorted(self.graph[src])

    def get_nodes(self) -> set[Any]:
        """Returns the set of all nodes in the graph."""
        return self.nodes

    def get_out_degree(self, src: Any) -> int:
        """Returns the out-degree of the given node."""
        return len(self.graph[src])

    def get_in_degree(self, src: Any) -> int:
        """Returns the in-degree of the given node."""
        return int(self.ingress[src])

    def check_node(self, src: Any) -> bool:
        """Checks if the node exists in the graph."""
        return src in self.nodes

    def check_edge(self, src: Any, dst: Any) -> bool:
        """Checks if there is an edge from src to dst."""
        return dst in self.graph[src]


class DirectedGraph(Graph):
    """Directed graph.

    A directed graph where edges have a direction from source to destination. This class extends the
    base Graph class and implements directed edge addition, ensuring no duplicate edges from the same
    source. It tracks in-degrees for topological sorting and other directed graph algorithms.
    """

    def add_edge(self, src: Any, dst: Any) -> None:
        """Adds a directed edge from src to dst."""
        if dst in self.graph[src]:
            raise ValueError(f"edge from {src} to {dst} already exists")
        self.graph[src].add(dst)
        self.ingress[dst] += 1
        self.nodes.update([src, dst])


class UndirectedGraph(Graph):
    """Undirected graph.

    An undirected graph where edges are bidirectional. This class extends the base Graph class and
    implements undirected edge addition, maintaining symmetry in the adjacency list. It updates both
    directions and ingress counts for connectivity analysis in undirected graph problems.
    """

    def add_edge(self, src: Any, dst: Any) -> None:
        """Adds an undirected edge between src and dst."""
        if dst in self.graph[src]:
            raise ValueError(f"edge from {src} to {dst} already exists")
        self.graph[src].add(dst)
        self.graph[dst].add(src)
        self.ingress[src] += 1
        self.ingress[dst] += 1
        self.nodes.update([src, dst])
