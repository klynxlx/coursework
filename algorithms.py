import random
import time

from config import (
    MAX_ANTS,
    MAX_ANT_WEIGHT,
    MAX_EVAPORATION,
    MAX_ITERATIONS,
    MIN_ANTS,
    MIN_ANT_WEIGHT,
    MIN_EVAPORATION,
    MIN_ITERATIONS,
)
from utils import (
    calculate_objective,
    edge_key,
    get_outgoing_edges,
    input_float_in_range,
    input_int_in_range,
    route_to_string,
)

solutions = []


def greedy_algorithm(data):
    best_route = None
    best_edges = None
    best_value = -1

    L = data["L"]

    for start_vertex in data["vertices"]:
        visited = {start_vertex}
        current = start_vertex
        route = [start_vertex]
        route_edges = []
        current_length = 0

        while current_length < L:
            candidates = get_outgoing_edges(data, current, visited)

            if not candidates:
                break

            # Вибір ребра з максимальною ймовірністю.
            # Якщо однакова ймовірність — менша довжина.
            candidates.sort(
                key=lambda e: (-e["probability"], e["length"], e["to"])
            )

            selected = candidates[0]
            route_edges.append(selected)

            if current_length + selected["length"] <= L:
                current_length += selected["length"]
                current = selected["to"]
                visited.add(current)
                route.append(current)
            else:
                remaining = L - current_length
                part = remaining / selected["length"]
                route.append((selected["to"], part))
                current_length = L
                break

        if current_length == L:
            value = calculate_objective(route_edges)

            if value > best_value:
                best_value = value
                best_route = route
                best_edges = route_edges

    if best_route is None:
        return [], 0

    return best_route, best_value

def choose_edge_by_probability(candidates, pheromone, alpha, beta, gamma, L):
    values = []
    total = 0

    for edge in candidates:
        key = edge_key(edge)
        tau = pheromone.get(key, 1.0)
        probability = edge["probability"]
        length_factor = edge["length"] / L

        value = (tau ** alpha) * (probability ** beta) * (length_factor ** gamma)

        values.append((edge, value))
        total += value

    if total == 0:
        return random.choice(candidates)

    r = random.uniform(0, total)
    current_sum = 0

    for edge, value in values:
        current_sum += value
        if current_sum >= r:
            return edge

    return values[-1][0]

def build_ant_route(data, start_vertex, pheromone, alpha, beta, gamma):
    L = data["L"]

    visited = {start_vertex}
    current = start_vertex
    route = [start_vertex]
    route_edges = []
    current_length = 0

    while current_length < L:
        candidates = get_outgoing_edges(data, current, visited)

        if not candidates:
            return None, None, 0

        selected = choose_edge_by_probability(
            candidates, pheromone, alpha, beta, gamma, L
        )

        route_edges.append(selected)

        if current_length + selected["length"] <= L:
            current_length += selected["length"]
            current = selected["to"]
            visited.add(current)
            route.append(current)
        else:
            remaining = L - current_length
            part = remaining / selected["length"]
            route.append((selected["to"], part))
            current_length = L
            break

    value = calculate_objective(route_edges)
    return route, route_edges, value

def ant_colony_algorithm(data):
    print("\nПараметри алгоритму мурашиної колонії")
    I = input_int_in_range("Кількість ітерацій Imax", MIN_ITERATIONS, MAX_ITERATIONS)
    M = input_int_in_range(
        "Кількість мурах M для кожної стартової вершини",
        MIN_ANTS,
        MAX_ANTS
    )

    Q = 1.0
    tau0 = 1.0

    alpha = input_float_in_range(
        "alpha - вага феромону",
        MIN_ANT_WEIGHT,
        MAX_ANT_WEIGHT
    )
    beta = input_float_in_range(
        "beta - вага ймовірності p",
        MIN_ANT_WEIGHT,
        MAX_ANT_WEIGHT
    )
    gamma = input_float_in_range(
        "gamma - вага довжини дороги",
        MIN_ANT_WEIGHT,
        MAX_ANT_WEIGHT
    )
    rho = input_float_in_range(
        "rho - коефіцієнт випаровування феромону",
        MIN_EVAPORATION,
        MAX_EVAPORATION
    )

    pheromone = {}

    for edge in data["edges"]:
        pheromone[edge_key(edge)] = tau0

    global_best_route = None
    global_best_edges = None
    global_best_value = -1

    for iteration in range(I):
        iteration_routes = []

        for start_vertex in data["vertices"]:
            for _ in range(M):
                route, route_edges, value = build_ant_route(
                    data, start_vertex, pheromone, alpha, beta, gamma
                )

                if route is not None:
                    iteration_routes.append((route, route_edges, value))

                    if value > global_best_value:
                        global_best_value = value
                        global_best_route = route
                        global_best_edges = route_edges

        # Випаровування феромону
        for key in pheromone:
            pheromone[key] = (1 - rho) * pheromone[key]

        # Посилення феромону на маршрутах
        for route, route_edges, value in iteration_routes:
            delta = Q * value

            for edge in route_edges:
                key = edge_key(edge)
                pheromone[key] += delta

    if global_best_route is None:
        return [], 0

    return global_best_route, global_best_value

def solve_task(data):
    global solutions
    solutions = []

    print("\nРозв’язання задачі всіма алгоритмами")

    start_time = time.time()
    route, value = greedy_algorithm(data)
    execution_time = time.time() - start_time

    solutions.append({
        "algorithm": "Жадібний алгоритм",
        "route": route,
        "value": value,
        "time": execution_time
    })

    start_time = time.time()
    route, value = ant_colony_algorithm(data)
    execution_time = time.time() - start_time

    solutions.append({
        "algorithm": "Алгоритм мурашиної колонії",
        "route": route,
        "value": value,
        "time": execution_time
    })

    print_solutions()

def print_solutions():
    if not solutions:
        print("Розв’язки ще не отримані.")
        return

    print("\nРезультати розв’язання задачі")

    for solution in solutions:
        print("-" * 60)
        print("Алгоритм:", solution["algorithm"])
        print("Маршрут:", route_to_string(solution["route"]))
        print("Значення ЦФ:", solution["value"])
        print("Час роботи:", round(solution["time"], 6), "с")

def ant_colony_algorithm_for_experiment(data, I, M, alpha, beta, gamma, rho):
    Q = 1.0
    tau0 = 1.0

    pheromone = {}

    for edge in data["edges"]:
        pheromone[edge_key(edge)] = tau0

    global_best_route = None
    global_best_value = -1

    for _ in range(I):
        iteration_routes = []

        for start_vertex in data["vertices"]:
            for _ in range(M):
                route, route_edges, value = build_ant_route(
                    data, start_vertex, pheromone, alpha, beta, gamma
                )

                if route is not None:
                    iteration_routes.append((route, route_edges, value))

                    if value > global_best_value:
                        global_best_value = value
                        global_best_route = route

        for key in pheromone:
            pheromone[key] = (1 - rho) * pheromone[key]

        for route, route_edges, value in iteration_routes:
            delta = Q * value

            for edge in route_edges:
                key = edge_key(edge)
                pheromone[key] += delta

    if global_best_route is None:
        return [], 0

    return global_best_route, global_best_value
