import math
import random
import time

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    plt = None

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
    find_edge,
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
    show_details = input("Показувати деталі роботи феромону? [y/n]: ").strip().lower() == "y"

    pheromone = {}

    for edge in data["edges"]:
        pheromone[edge_key(edge)] = tau0

    global_best_route = None
    global_best_edges = None
    global_best_value = -1

    for iteration in range(I):
        iteration_routes = []
        iteration_best_route = None
        iteration_best_value = -1
        pheromone_before_update = pheromone.copy()

        for start_vertex in data["vertices"]:
            for _ in range(M):
                route, route_edges, value = build_ant_route(
                    data, start_vertex, pheromone, alpha, beta, gamma
                )

                if route is not None:
                    iteration_routes.append((route, route_edges, value))

                    if value > iteration_best_value:
                        iteration_best_value = value
                        iteration_best_route = route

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

        if show_details:
            print_ant_iteration_details(
                iteration + 1,
                iteration_routes,
                iteration_best_route,
                iteration_best_value,
                global_best_route,
                global_best_value,
                pheromone_before_update,
                pheromone,
                data
            )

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

    print_solutions(data)

def get_route_vertex_name(route_item):
    if isinstance(route_item, tuple):
        return route_item[0]
    return route_item

def get_route_edges_with_parts(data, route):
    route_edges = []

    for index in range(len(route) - 1):
        start = get_route_vertex_name(route[index])
        end = get_route_vertex_name(route[index + 1])
        edge = find_edge(data, start, end)

        if edge is None:
            continue

        part = 1.0
        if isinstance(route[index + 1], tuple):
            part = route[index + 1][1]

        route_edges.append((edge, part))

    return route_edges

def print_ant_iteration_details(
        iteration,
        iteration_routes,
        iteration_best_route,
        iteration_best_value,
        global_best_route,
        global_best_value,
        pheromone_before_update,
        pheromone_after_update,
        data):
    print("\n" + "-" * 60)
    print(f"Ітерація {iteration}")
    print("Кількість допустимих маршрутів мурах:", len(iteration_routes))

    if iteration_best_route is None:
        print("На цій ітерації допустимі маршрути не побудовано.")
        return

    print("Найкращий маршрут ітерації:", route_to_string(iteration_best_route))
    print("ЦФ найкращого маршруту ітерації:", iteration_best_value)
    print("Поточний глобальний рекорд:", global_best_value)
    print("Глобально найкращий маршрут:", route_to_string(global_best_route))
    print("\nДуги з найбільшим феромоном після оновлення:")

    top_pheromone = sorted(
        pheromone_after_update.items(),
        key=lambda item: item[1],
        reverse=True
    )[:5]

    for key, after_value in top_pheromone:
        before_value = pheromone_before_update.get(key, 0)
        change = after_value - before_value
        print(
            f"{key[0]} -> {key[1]}: "
            f"було {before_value:.4f}, стало {after_value:.4f}, "
            f"зміна {change:+.4f}"
        )

    print("\nПриклад впливу феромону на вибір наступної дуги:")
    explain_next_ant_choice(data, pheromone_after_update, global_best_route)

def explain_next_ant_choice(data, pheromone, route):
    if not route:
        return

    current = get_route_vertex_name(route[0])
    visited = {current}
    candidates = get_outgoing_edges(data, current, visited)

    if not candidates:
        print("Для стартової вершини немає доступних дуг.")
        return

    weights = []
    total = 0

    for edge in candidates:
        tau = pheromone.get(edge_key(edge), 1.0)
        value = tau * edge["probability"]
        weights.append((edge, tau, value))
        total += value

    for edge, tau, value in sorted(weights, key=lambda item: item[2], reverse=True)[:5]:
        probability = value / total if total > 0 else 0
        print(
            f"{edge['from']} -> {edge['to']}: "
            f"феромон = {tau:.4f}, p = {edge['probability']}, "
            f"умовна ймовірність вибору = {probability:.3f}"
        )

def print_route_details(data, route):
    if not route:
        print("Деталізація маршруту: маршрут не знайдено.")
        return

    route_edges = get_route_edges_with_parts(data, route)
    current_length = 0

    print("Деталізація побудованого маршруту:")

    for step, (edge, part) in enumerate(route_edges, start=1):
        used_length = edge["length"] * part
        current_length += used_length

        if part < 1:
            finish_text = f", використано {part:.2f} частини останньої дуги"
        else:
            finish_text = ""

        print(
            f"{step}. {edge['from']} -> {edge['to']}; "
            f"довжина дуги = {edge['length']}; "
            f"використана довжина = {used_length:.2f}; "
            f"накопичена довжина = {current_length:.2f}; "
            f"p = {edge['probability']}{finish_text}"
        )

def visualize_route(data, route, title):
    if plt is None:
        print("Візуалізацію не побудовано: потрібно встановити matplotlib.")
        return

    if not route:
        return

    vertices = data["vertices"]
    route_edges = get_route_edges_with_parts(data, route)

    if not route_edges:
        return

    route_vertices = []
    route_vertex_set = set()

    route_vertices.append(get_route_vertex_name(route[0]))
    route_vertex_set.add(route_vertices[0])

    for item in route[1:]:
        vertex = get_route_vertex_name(item)
        route_vertices.append(vertex)
        route_vertex_set.add(vertex)

    route_edge_keys = {
        (edge["from"], edge["to"])
        for edge, _ in route_edges
    }

    positions = {}

    for index, vertex in enumerate(vertices):
        angle = 2 * math.pi * index / len(vertices)
        positions[vertex] = (math.cos(angle), math.sin(angle))

    figure, axis = plt.subplots(figsize=(9, 9))
    axis.set_title(title)
    axis.axis("off")
    axis.set_aspect("equal")

    for edge in data["edges"]:
        start = positions[edge["from"]]
        end = positions[edge["to"]]
        is_route_edge = (edge["from"], edge["to"]) in route_edge_keys

        axis.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={
                "arrowstyle": "->",
                "color": "red" if is_route_edge else "lightgray",
                "linewidth": 2.8 if is_route_edge else 0.8,
                "alpha": 0.95 if is_route_edge else 0.25,
                "shrinkA": 13,
                "shrinkB": 13
            }
        )

    for index, (edge, part) in enumerate(route_edges, start=1):
        start = positions[edge["from"]]
        end = positions[edge["to"]]
        middle_x = (start[0] + end[0]) / 2
        middle_y = (start[1] + end[1]) / 2
        is_partial = part < 1
        label = f"l={edge['length']}, p={edge['probability']}"

        if is_partial:
            label += f"\nчастка={part:.2f}"

        axis.text(
            middle_x,
            middle_y,
            label,
            ha="center",
            va="center",
            fontsize=8,
            color="darkred",
            bbox={
                "boxstyle": "round,pad=0.25",
                "facecolor": "white",
                "edgecolor": "red",
                "alpha": 0.95
            }
        )

    for vertex in vertices:
        x, y = positions[vertex]
        is_start = vertex == route_vertices[0]
        is_finish = vertex == route_vertices[-1]

        if is_start:
            color = "lightgreen"
        elif is_finish:
            color = "lightsalmon"
        elif vertex in route_vertex_set:
            color = "#ffe5e5"
        else:
            color = "white"

        axis.scatter(
            x,
            y,
            s=520 if vertex in route_vertex_set else 360,
            color=color,
            edgecolors="black",
            linewidths=1.4,
            zorder=3
        )
        axis.text(x, y, vertex, ha="center", va="center", zorder=4, fontsize=10)

    start_x, start_y = positions[route_vertices[0]]
    finish_x, finish_y = positions[route_vertices[-1]]
    axis.text(start_x, start_y + 0.13, "старт", ha="center", fontsize=9, color="darkgreen")
    axis.text(finish_x, finish_y + 0.13, "фініш", ha="center", fontsize=9, color="darkred")

    for index, vertex in enumerate(route_vertices):
        x, y = positions[vertex]
        axis.text(
            x,
            y - 0.13,
            f"{index}",
            ha="center",
            va="center",
            fontsize=8,
            color="red",
            zorder=5
        )

    total_used_length = sum(edge["length"] * part for edge, part in route_edges)
    min_probability = min(edge["probability"] for edge, _ in route_edges)
    axis.text(
        0.5,
        0.02,
        f"Загальна використана довжина: {total_used_length:.2f}; "
        f"значення ЦФ: {min_probability}; "
        f"червоним виділено побудований маршрут",
        transform=axis.transAxes,
        ha="center",
        va="bottom",
        fontsize=10,
        bbox={
            "boxstyle": "round,pad=0.35",
            "facecolor": "#f7f7f7",
            "edgecolor": "lightgray"
        }
    )

    plt.tight_layout()
    plt.show()

def visualize_full_graph(data, route, title):
    if plt is None:
        return

    if not route:
        return

    vertices = data["vertices"]
    route_edges = get_route_edges_with_parts(data, route)
    route_edge_keys = {
        (edge["from"], edge["to"])
        for edge, _ in route_edges
    }
    positions = {}

    for index, vertex in enumerate(vertices):
        angle = 2 * math.pi * index / len(vertices)
        positions[vertex] = (math.cos(angle), math.sin(angle))

    figure, axis = plt.subplots(figsize=(8, 8))
    axis.set_title(f"{title}: граф задачі")
    axis.axis("off")

    for edge in data["edges"]:
        start = positions[edge["from"]]
        end = positions[edge["to"]]
        is_route_edge = (edge["from"], edge["to"]) in route_edge_keys
        color = "red" if is_route_edge else "lightgray"
        line_width = 2.5 if is_route_edge else 0.8
        alpha = 0.95 if is_route_edge else 0.25

        axis.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={
                "arrowstyle": "->",
                "color": color,
                "linewidth": line_width,
                "alpha": alpha,
                "shrinkA": 12,
                "shrinkB": 12
            }
        )

    for vertex, (x, y) in positions.items():
        axis.scatter(x, y, s=350, color="white", edgecolors="black", zorder=3)
        axis.text(x, y, vertex, ha="center", va="center", zorder=4)

    plt.tight_layout()
    plt.show()

def print_solutions(data=None):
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

        if data is not None:
            print_route_details(data, solution["route"])
            visualize_route(
                data,
                solution["route"],
                f"{solution['algorithm']}: побудований маршрут"
            )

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
                        print("Новий рекорд:", global_best_value)
        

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
