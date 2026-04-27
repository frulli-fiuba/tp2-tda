
from collections.abc import Sequence
from dataclasses import dataclass
from collections import deque


def main(s1: int, s2: int, relaciones: list[tuple[int, int, int]]) -> tuple[set[int], set[int]]:
    graph = create_net(relaciones)
    
    edmonds_karp(graph, s1, s2)
    
    a = get_reachable_nodes(graph, s1)
    b = {node for node in graph.nodes} - a

    return a, b
    

@dataclass
class Edge:
    origin: int
    destination: int
    capacity: int = 0
    flow: int = 0
    reverse: "Edge" = None

    def update_flow(self, flow: int):
        self.flow += flow
        self.reverse.capacity += flow

    @property
    def residual_capacity(self) -> int:
        return self.capacity - self.flow


class Node:
    def __init__(self, node: int):
        self.node = node
        self.edges = []

    def add_edge(self, edge: Edge):
        self.edges.append(edge)


class Graph:
    def __init__(self):
        self.nodes = {}

    def add_node(self, node: int):
        self.nodes[node] = Node(node=node)
    
    def add_edge_with_reverse(self, origin: int, destination: int, capacity: int = 0):
        edge = Edge(origin=origin, destination=destination, capacity=capacity)
        edge_reverse = Edge(origin=destination, destination=origin, capacity=capacity)
        
        edge.reverse = edge_reverse
        edge_reverse.reverse = edge
        
        self.nodes[origin].add_edge(edge)
        self.nodes[destination].add_edge(edge_reverse)

    def node_exists(self, node: int):
        return node in self.nodes


def get_reachable_nodes(graph: Graph, s:int):
    queue = deque([s])
    reachables = {s}
    while queue:
        current = queue.popleft()
        for edge in graph.nodes[current].edges:
            if edge.residual_capacity > 0:
                if edge.destination not in reachables and edge.destination != s:
                    reachables.add(edge.destination)
                    queue.append(edge.destination)
    return reachables


def bfs(graph: Graph, s: int, t: int):
    queue = deque([s])
    parent_edge = {}
    while queue:
        current = queue.popleft()
        if current == t:
            break
        for edge in graph.nodes[current].edges:
            if edge.residual_capacity > 0:
                if edge.destination not in parent_edge and edge.destination != s:
                    parent_edge[edge.destination] = edge
                    queue.append(edge.destination)
    
    if t not in parent_edge:
        return None
    
    path = []
    current_node = t
    while current_node != s:
        edge = parent_edge[current_node]
        path.append(edge)
        current_node = edge.origin
    
    path.reverse()
    return path


def update_path_flow(path: list["Edge"], flow: int):
    for edge in path:
        edge.flow += flow
        edge.reverse.flow -= flow


def get_bottleneck(path: list["Edge"]):
    return min([edge.residual_capacity for edge in path])


def edmonds_karp(graph: Graph, s: int, t: int):
    while path := bfs(graph, s, t):
        bottleneck = get_bottleneck(path)
        update_path_flow(path, flow=bottleneck)


def create_net(relationships: list[tuple[int, int, int]]):
    """
    Armo directamente el grafo residual
    """
    graph = Graph()

    for relation in relationships:
        a = relation[0]
        b = relation[1]
        i = relation[2]

        if not graph.node_exists(a):
            graph.add_node(a)
        
        if not graph.node_exists(b):
            graph.add_node(b)
        
        graph.add_edge_with_reverse(a, b, i)
    
    return graph