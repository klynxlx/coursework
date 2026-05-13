import json
import random

from config import (
    MAX_DENSITY,
    MAX_VERTICES,
    MIN_DENSITY,
    MIN_VERTICES,
)
from utils import (
    create_random_task,
    find_edge,
    has_route_of_required_length,
)


def input_task_manually():
    n = int(input("Введіть кількість контрольних точок n: "))
    vertices = [f"v{i + 1}" for i in range(n)]
    print("Вершини створено автоматично:", vertices)

    m = int(input("Введіть кількість дуг m: "))
    edges = []

    for i in range(m):
        print(f"\nДуга {i + 1}:")
        start = input("Початкова вершина: ")
        end = input("Кінцева вершина: ")
        length = float(input("Довжина дороги: "))
        probability = float(input("Імовірність безпроблемного проїзду: "))

        edges.append({
            "from": start,
            "to": end,
            "length": length,
            "probability": probability
        })

    L = float(input("Введіть необхідну довжину маршруту L: "))

    return {
        "vertices": vertices,
        "edges": edges,
        "L": L
    }

def generate_task():
    n = random.randint(MIN_VERTICES, MAX_VERTICES)
    d = round(random.uniform(MIN_DENSITY, MAX_DENSITY), 2)
    data = create_random_task(n, d)

    print("\nДані згенеровано автоматично:")
    print("Кількість контрольних точок n =", n)
    print("Щільність графа d =", d)
    print("Необхідна довжина маршруту L =", data["L"])
    print("Кількість дуг m =", len(data["edges"]))

    return data

def read_task_from_file():
    filename = input("Введіть назву файлу: ")

    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)

def save_task_to_file(data):
    filename = input("Введіть назву файлу для збереження: ")

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    print("Дані задачі збережено у файл.")

def print_task(data):
    print("\nДані індивідуальної задачі")
    print("Вершини:", data["vertices"])
    if "density" in data:
        print("Щільність графа d =", data["density"])
    print("Необхідна довжина маршруту L =", data["L"])
    print("\nДуги:")

    for edge in data["edges"]:
        print(
            f"{edge['from']} -> {edge['to']}; "
            f"довжина = {edge['length']}; "
            f"p = {edge['probability']}"
        )

def edit_task(data):
    while True:
        print("\nРедагування індивідуальної задачі")
        print("1 - Змінити необхідну довжину маршруту L")
        print("2 - Додати контрольну точку")
        print("3 - Додати дугу")
        print("4 - Змінити дугу")
        print("5 - Видалити дугу")
        print("6 - Вивести поточні дані")
        print("0 - Повернутися до головного меню")

        choice = input("Ваш вибір: ")

        if choice == "1":
            data["L"] = float(input("Нове значення L: "))

            if not has_route_of_required_length(data):
                print("Увага: зараз у графі немає маршруту довжини L.")

        elif choice == "2":
            vertex = input("Назва нової вершини: ")

            if vertex in data["vertices"]:
                print("Така вершина вже існує.")
            else:
                data["vertices"].append(vertex)
                print("Вершину додано.")

        elif choice == "3":
            start = input("Початкова вершина: ")
            end = input("Кінцева вершина: ")

            if start not in data["vertices"] or end not in data["vertices"]:
                print("Одна або обидві вершини відсутні у задачі.")
                continue

            if start == end:
                print("Початкова і кінцева вершини мають бути різними.")
                continue

            if find_edge(data, start, end) is not None:
                print("Така дуга вже існує.")
                continue

            data["edges"].append({
                "from": start,
                "to": end,
                "length": float(input("Довжина дороги: ")),
                "probability": float(input("Імовірність безпроблемного проїзду: "))
            })
            print("Дугу додано.")

        elif choice == "4":
            start = input("Початкова вершина дуги: ")
            end = input("Кінцева вершина дуги: ")
            edge = find_edge(data, start, end)

            if edge is None:
                print("Такої дуги немає.")
                continue

            edge["length"] = float(input("Нова довжина дороги: "))
            edge["probability"] = float(input("Нова імовірність безпроблемного проїзду: "))
            print("Дугу змінено.")

        elif choice == "5":
            start = input("Початкова вершина дуги: ")
            end = input("Кінцева вершина дуги: ")
            edge = find_edge(data, start, end)

            if edge is None:
                print("Такої дуги немає.")
                continue

            data["edges"].remove(edge)
            print("Дугу видалено.")

            if not has_route_of_required_length(data):
                print("Увага: після видалення немає маршруту довжини L.")

        elif choice == "6":
            print_task(data)

        elif choice == "0":
            break

        else:
            print("Невірний вибір. Спробуйте ще раз.")
