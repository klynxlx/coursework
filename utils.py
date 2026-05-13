import random

from config import (
    MAX_EDGE_LENGTH,
    MAX_PROBABILITY,
    MIN_EDGE_LENGTH,
    MIN_PROBABILITY,
)


def edge_key(edge):
    return edge["from"], edge["to"]

def get_outgoing_edges(data, current, visited):
    result = []
    for edge in data["edges"]:
        if edge["from"] == current and edge["to"] not in visited:
            result.append(edge)
    return result

def route_to_string(route):
    parts = []
    for item in route:
        if isinstance(item, tuple):
            parts.append(f"{item[0]}({item[1]:.2f})")
        else:
            parts.append(item)
    return " -> ".join(parts)

def calculate_objective(route_edges):
    if not route_edges:
        return 0
    return min(edge["probability"] for edge in route_edges)

def has_route_of_required_length(data):
    L = data["L"]

    def dfs(current, visited, current_length):
        for edge in get_outgoing_edges(data, current, visited):
            next_length = current_length + edge["length"]

            if next_length >= L:
                return True

            visited.add(edge["to"])
            if dfs(edge["to"], visited, next_length):
                return True
            visited.remove(edge["to"])

        return False

    for vertex in data["vertices"]:
        if dfs(vertex, {vertex}, 0):
            return True

    return L == 0

def find_edge(data, start, end):
    for edge in data["edges"]:
        if edge["from"] == start and edge["to"] == end:
            return edge
    return None

def input_int_in_range(prompt, min_value, max_value):
    while True:
        value = int(input(f"{prompt} [{min_value}..{max_value}]: "))

        if min_value <= value <= max_value:
            return value

        print(f"Значення має бути в межах [{min_value}..{max_value}].")

def input_float_in_range(prompt, min_value, max_value):
    while True:
        value = float(input(f"{prompt} [{min_value}..{max_value}]: "))

        if min_value <= value <= max_value:
            return value

        print(f"Значення має бути в межах [{min_value}..{max_value}].")

def ensure_task_has_required_route(data):
    if len(data["vertices"]) < 2:
        return

    vertices = data["vertices"]
    chain_length = 0

    for i in range(len(vertices) - 1):
        start = vertices[i]
        end = vertices[i + 1]
        edge = find_edge(data, start, end)

        if edge is None:
            edge = {
                "from": start,
                "to": end,
                "length": random.randint(MIN_EDGE_LENGTH, MAX_EDGE_LENGTH),
                "probability": round(random.uniform(MIN_PROBABILITY, MAX_PROBABILITY), 2)
            }
            data["edges"].append(edge)

        reverse_edge = find_edge(data, end, start)

        if reverse_edge is None:
            data["edges"].append({
                "from": end,
                "to": start,
                "length": edge["length"],
                "probability": edge["probability"]
            })

        chain_length += edge["length"]

    if chain_length < data["L"]:
        extra_length = data["L"] - chain_length
        last_start = vertices[-2]
        last_end = vertices[-1]
        last_edge = find_edge(data, last_start, last_end)
        reverse_edge = find_edge(data, last_end, last_start)

        last_edge["length"] = min(MAX_EDGE_LENGTH, last_edge["length"] + extra_length)

        if reverse_edge is not None:
            reverse_edge["length"] = last_edge["length"]

def create_random_task(n, d, L=None):
    vertices = [f"v{i + 1}" for i in range(n)]
    required_edges = round(d * n * (n - 1))

    edges = []
    base_chain_length = 0

    # Базовий ланцюг для забезпечення зв'язності.
    for i in range(n - 1):
        length = random.randint(MIN_EDGE_LENGTH, MAX_EDGE_LENGTH)
        probability = round(random.uniform(MIN_PROBABILITY, MAX_PROBABILITY), 2)
        base_chain_length += length

        edges.append({
            "from": vertices[i],
            "to": vertices[i + 1],
            "length": length,
            "probability": probability
        })

        edges.append({
            "from": vertices[i + 1],
            "to": vertices[i],
            "length": length,
            "probability": probability
        })

    # Додаткові дуги для досягнення заданої щільності.
    while len(edges) < required_edges:
        start = random.choice(vertices)
        end = random.choice(vertices)

        if start == end:
            continue

        exists = any(e["from"] == start and e["to"] == end for e in edges)

        if not exists:
            edges.append({
                "from": start,
                "to": end,
                "length": random.randint(MIN_EDGE_LENGTH, MAX_EDGE_LENGTH),
                "probability": round(random.uniform(MIN_PROBABILITY, MAX_PROBABILITY), 2)
            })

    if L is None:
        min_route_length = max(MIN_EDGE_LENGTH, round(base_chain_length * 0.4))
        L = random.randint(min_route_length, base_chain_length)

    data = {
        "vertices": vertices,
        "edges": edges,
        "L": L,
        "density": d
    }

    ensure_task_has_required_route(data)
    return data
