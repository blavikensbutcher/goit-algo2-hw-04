from typing import Any


from collections import deque, defaultdict


class FlowNetwork:
    def __init__(self):
        self.graph = defaultdict[Any, dict](dict)

    def add_edge(self, u, v, capacity):
        if v not in self.graph[u]:
            self.graph[u][v] = 0
        if u not in self.graph[v]:
            self.graph[v][u] = 0
        self.graph[u][v] += capacity

    def bfs(self, source, sink, parent):
        visited = {source}
        queue = deque([source])

        while queue:
            node = queue.popleft()
            for neighbor, capacity in self.graph[node].items():
                if neighbor not in visited and capacity > 0:
                    visited.add(neighbor)
                    parent[neighbor] = node
                    if neighbor == sink:
                        return True
                    queue.append(neighbor)
        return False

    def edmonds_karp(self, source, sink):
        parent = {}
        max_flow = 0
        iteration = 0
        augmenting_paths = []

        while self.bfs(source, sink, parent):
            iteration += 1
            path_flow = float("inf")
            path = []
            v = sink

            while v != source:
                u = parent[v]
                path_flow = min(path_flow, self.graph[u][v])
                path.append((u, v))
                v = u
            path.reverse()

            v = sink
            while v != source:
                u = parent[v]
                self.graph[u][v] -= path_flow
                self.graph[v][u] += path_flow
                v = u

            max_flow += path_flow
            augmenting_paths.append(
                {
                    "step": iteration,
                    "path": " -> ".join(
                        [source] + [edge[1] for edge in path]
                    ),
                    "flow": path_flow,
                }
            )
            parent = {}

        return max_flow, augmenting_paths

    def get_flow_on_edge(self, u, v):
        return self.graph.get(v, {}).get(u, 0)


def build_logistics_network():
    network = FlowNetwork()
    original_edges = []

    terminal_edges = [
        ("Термінал 1", "Склад 1", 25),
        ("Термінал 1", "Склад 2", 20),
        ("Термінал 1", "Склад 3", 15),
        ("Термінал 2", "Склад 3", 15),
        ("Термінал 2", "Склад 4", 30),
        ("Термінал 2", "Склад 2", 10),
    ]

    warehouse_edges = [
        ("Склад 1", "Магазин 1", 15),
        ("Склад 1", "Магазин 2", 10),
        ("Склад 1", "Магазин 3", 20),
        ("Склад 2", "Магазин 4", 15),
        ("Склад 2", "Магазин 5", 10),
        ("Склад 2", "Магазин 6", 25),
        ("Склад 3", "Магазин 7", 20),
        ("Склад 3", "Магазин 8", 15),
        ("Склад 3", "Магазин 9", 10),
        ("Склад 4", "Магазин 10", 20),
        ("Склад 4", "Магазин 11", 10),
        ("Склад 4", "Магазин 12", 15),
        ("Склад 4", "Магазин 13", 5),
        ("Склад 4", "Магазин 14", 10),
    ]

    super_source = "Джерело"
    super_sink = "Сток"

    for terminal in ["Термінал 1", "Термінал 2"]:
        network.add_edge(super_source, terminal, 10**9)
        original_edges.append((super_source, terminal, 10**9))

    for shop in [f"Магазин {i}" for i in range(1, 15)]:
        network.add_edge(shop, super_sink, 10**9)
        original_edges.append((shop, super_sink, 10**9))

    for u, v, capacity in terminal_edges + warehouse_edges:
        network.add_edge(u, v, capacity)
        original_edges.append((u, v, capacity))

    return network, original_edges, super_source, super_sink


def allocate_shared_warehouse_flow(
    terminal_inflows, warehouse_outflows, warehouse_name
):
    total_in = sum(terminal_inflows.values())
    if total_in == 0:
        return {terminal: {} for terminal in terminal_inflows}

    allocation = {terminal: {} for terminal in terminal_inflows}
    for shop, outflow in warehouse_outflows.items():
        for terminal, inflow in terminal_inflows.items():
            share = outflow * inflow / total_in
            allocation[terminal][shop] = share
    return allocation


def calculate_terminal_to_shop_flows(network, original_edges):
    edge_flows = {}
    for u, v, capacity in original_edges:
        if capacity >= 10**8:
            continue
        edge_flows[(u, v)] = network.get_flow_on_edge(u, v)

    terminal_to_shop = defaultdict(lambda: defaultdict(float))

    warehouse_shop_map = {
        "Склад 1": ["Магазин 1", "Магазин 2", "Магазин 3"],
        "Склад 2": ["Магазин 4", "Магазин 5", "Магазин 6"],
        "Склад 3": ["Магазин 7", "Магазин 8", "Магазин 9"],
        "Склад 4": [
            "Магазин 10",
            "Магазин 11",
            "Магазин 12",
            "Магазин 13",
            "Магазин 14",
        ],
    }

    for shop in warehouse_shop_map["Склад 1"]:
        flow = edge_flows[("Склад 1", shop)]
        terminal_to_shop["Термінал 1"][shop] += flow

    for shop in warehouse_shop_map["Склад 4"]:
        flow = edge_flows[("Склад 4", shop)]
        terminal_to_shop["Термінал 2"][shop] += flow

    shared_warehouses = {
        "Склад 2": {
            "Термінал 1": edge_flows[("Термінал 1", "Склад 2")],
            "Термінал 2": edge_flows[("Термінал 2", "Склад 2")],
        },
        "Склад 3": {
            "Термінал 1": edge_flows[("Термінал 1", "Склад 3")],
            "Термінал 2": edge_flows[("Термінал 2", "Склад 3")],
        },
    }

    for warehouse, terminal_inflows in shared_warehouses.items():
        warehouse_outflows = {
            shop: edge_flows[(warehouse, shop)]
            for shop in warehouse_shop_map[warehouse]
        }
        allocation = allocate_shared_warehouse_flow(
            terminal_inflows, warehouse_outflows, warehouse
        )
        for terminal, shop_flows in allocation.items():
            for shop, flow in shop_flows.items():
                terminal_to_shop[terminal][shop] += flow

    return edge_flows, terminal_to_shop


def print_results(max_flow, augmenting_paths, edge_flows, terminal_to_shop):
    print("=" * 60)
    print("МАКСИМАЛЬНИЙ ПОТІК У ЛОГІСТИЧНІЙ МЕРЕЖІ")
    print("=" * 60)
    print(f"\nЗагальний максимальний потік: {max_flow} одиниць\n")

    print("Покрокові збільшуючі шляхи (алгоритм Едмондса-Карпа):")
    print("-" * 60)
    for item in augmenting_paths:
        print(f"Крок {item['step']}: {item['path']}")
        print(f"         потік по шляху: {item['flow']}")
    print("-" * 60)

    print("\nПотоки на ребрах мережі:")
    print("-" * 60)
    for (u, v), flow in sorted(edge_flows.items()):
        print(f"{u:12} -> {v:12}: {flow:6.2f}")

    print("\n" + "=" * 60)
    print("ТАБЛИЦЯ ПОТОКІВ: ТЕРМІНАЛ -> МАГАЗИН")
    print("=" * 60)
    print(f"{'Термінал':<12} {'Магазин':<12} {'Фактичний потік':>18}")
    print("-" * 60)

    for terminal in ["Термінал 1", "Термінал 2"]:
        for shop_num in range(1, 15):
            shop = f"Магазин {shop_num}"
            flow = terminal_to_shop[terminal].get(shop, 0)
            print(f"{terminal:<12} {shop:<12} {flow:>18.2f}")

    print("-" * 60)
    t1_total = sum(terminal_to_shop["Термінал 1"].values())
    t2_total = sum(terminal_to_shop["Термінал 2"].values())
    print(f"Разом з Терміналу 1: {t1_total:.2f}")
    print(f"Разом з Терміналу 2: {t2_total:.2f}")


def main():
    network, original_edges, source, sink = build_logistics_network()
    max_flow, augmenting_paths = network.edmonds_karp(source, sink)
    edge_flows, terminal_to_shop = calculate_terminal_to_shop_flows(
        network, original_edges
    )
    print_results(max_flow, augmenting_paths, edge_flows, terminal_to_shop)


if __name__ == "__main__":
    main()
