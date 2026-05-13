import time

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    plt = None

from algorithms import ant_colony_algorithm_for_experiment, greedy_algorithm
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
from utils import create_random_task, input_float_in_range, input_int_in_range


def generate_task_for_experiment(n, d, L):
    return create_random_task(n, d, L)

def parse_float_values(text):
    return [float(value.strip()) for value in text.split(",") if value.strip()]

def parse_int_values(text):
    return [int(value.strip()) for value in text.split(",") if value.strip()]

def filter_values_in_range(values, min_value, max_value, parameter_name):
    valid_values = []

    for value in values:
        if min_value <= value <= max_value:
            valid_values.append(value)
        else:
            print(
                f"Значення {parameter_name} = {value} пропущено, "
                f"бо воно не входить у межі [{min_value}..{max_value}]."
            )

    return valid_values

def print_average_result(label, values, times):
    print(
        f"{label}: "
        f"середня ЦФ = {sum(values) / len(values):.4f}; "
        f"середній час = {sum(times) / len(times):.6f} с"
    )

def average(values):
    return sum(values) / len(values)

def show_plots(title, x_values, series, x_label):
    if plt is None:
        print("\nГрафіки не побудовано: потрібно встановити matplotlib.")
        print("Команда встановлення: python -m pip install matplotlib")
        return

    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    figure.suptitle(title)

    for item in series:
        axes[0].plot(
            x_values,
            item["values"],
            marker="o",
            label=item["label"]
        )
        axes[1].plot(
            x_values,
            item["times"],
            marker="o",
            label=item["label"]
        )

    axes[0].set_title("Порівняння за значенням ЦФ")
    axes[0].set_xlabel(x_label)
    axes[0].set_ylabel("Середнє значення ЦФ")
    axes[0].grid(True)
    axes[0].legend()

    axes[1].set_title("Порівняння за часом")
    axes[1].set_xlabel(x_label)
    axes[1].set_ylabel("Середній час, с")
    axes[1].grid(True)
    axes[1].legend()

    plt.tight_layout()
    plt.show()

def show_parameter_bar_plots(title, labels, values, times):
    if plt is None:
        print("\nГрафіки не побудовано: потрібно встановити matplotlib.")
        print("Команда встановлення: python -m pip install matplotlib")
        return

    figure, axes = plt.subplots(1, 2, figsize=(13, 5))
    figure.suptitle(title)
    positions = range(len(labels))

    axes[0].bar(positions, values)
    axes[0].set_title("Середнє значення ЦФ")
    axes[0].set_ylabel("ЦФ")
    axes[0].set_xticks(positions)
    axes[0].set_xticklabels(labels, rotation=35, ha="right")
    axes[0].grid(True, axis="y")

    axes[1].bar(positions, times)
    axes[1].set_title("Середній час")
    axes[1].set_ylabel("Час, с")
    axes[1].set_xticks(positions)
    axes[1].set_xticklabels(labels, rotation=35, ha="right")
    axes[1].grid(True, axis="y")

    plt.tight_layout()
    plt.show()

def compare_algorithms_by_dimension(n_from, n_to, step, count, d, L, params):
    print("\nПорівняння алгоритмів за впливом розмірності задачі")
    print("-" * 100)
    dimensions = []
    greedy_average_values = []
    greedy_average_times = []
    ant_average_values = []
    ant_average_times = []

    for n in range(n_from, n_to + 1, step):
        greedy_values = []
        greedy_times = []
        ant_values = []
        ant_times = []

        for _ in range(count):
            data = generate_task_for_experiment(n, d, L)

            start_time = time.time()
            _, greedy_value = greedy_algorithm(data)
            greedy_time = time.time() - start_time

            start_time = time.time()
            _, ant_value = ant_colony_algorithm_for_experiment(data, *params)
            ant_time = time.time() - start_time

            greedy_values.append(greedy_value)
            greedy_times.append(greedy_time)
            ant_values.append(ant_value)
            ant_times.append(ant_time)

        print(f"n = {n}")
        print_average_result("Жадібний алгоритм", greedy_values, greedy_times)
        print_average_result("Мурашиний алгоритм", ant_values, ant_times)
        print("-" * 100)
        dimensions.append(n)
        greedy_average_values.append(average(greedy_values))
        greedy_average_times.append(average(greedy_times))
        ant_average_values.append(average(ant_values))
        ant_average_times.append(average(ant_times))

    show_plots(
        "Порівняння алгоритмів за впливом розмірності задачі",
        dimensions,
        [
            {
                "label": "Жадібний алгоритм",
                "values": greedy_average_values,
                "times": greedy_average_times
            },
            {
                "label": "Мурашиний алгоритм",
                "values": ant_average_values,
                "times": ant_average_times
            }
        ],
        "Кількість контрольних точок n"
    )

def study_iteration_count(n, count, d, L, M, alpha, beta, gamma, rho):
    values = [max(1, round(n * factor)) for factor in (0.2, 0.4, 0.6, 0.8, 1.0)]

    print("\nДослідження впливу кількості ітерацій I")
    print("I = {0.2n, 0.4n, 0.6n, 0.8n, n} =", values)
    print("-" * 100)
    results_by_iteration = {
        I: {
            "values": [],
            "times": []
        }
        for I in values
    }

    for _ in range(count):
        data = generate_task_for_experiment(n, d, L)

        for I in values:
            start_time = time.time()
            _, ant_value = ant_colony_algorithm_for_experiment(
                data, I, M, alpha, beta, gamma, rho
            )
            ant_time = time.time() - start_time
            results_by_iteration[I]["values"].append(ant_value)
            results_by_iteration[I]["times"].append(ant_time)

    average_values = []
    average_times = []

    for I in values:
        ant_values = results_by_iteration[I]["values"]
        ant_times = results_by_iteration[I]["times"]

        print(f"I = {I}")
        print_average_result("Мурашиний алгоритм", ant_values, ant_times)
        print("-" * 100)
        average_values.append(average(ant_values))
        average_times.append(average(ant_times))

    show_plots(
        "Вплив кількості ітерацій I на мурашиний алгоритм",
        values,
        [
            {
                "label": "Мурашиний алгоритм",
                "values": average_values,
                "times": average_times
            }
        ],
        "Кількість ітерацій I"
    )

def study_ant_parameter(n, count, d, L, I, M, alpha, beta, gamma, rho):
    print("\nОберіть один або два параметри для дослідження")
    print("1 - alpha")
    print("2 - beta")
    print("3 - gamma")
    print("4 - rho")

    choice = input("Ваш вибір, наприклад 1 або 1,2: ")
    names = {
        "1": "alpha",
        "2": "beta",
        "3": "gamma",
        "4": "rho"
    }
    selected_keys = [key.strip() for key in choice.split(",") if key.strip()]

    if len(selected_keys) not in {1, 2} or any(key not in names for key in selected_keys):
        print("Потрібно обрати один або два параметри.")
        return

    if len(set(selected_keys)) != len(selected_keys):
        print("Параметри не повинні повторюватися.")
        return

    parameter_names = [names[key] for key in selected_keys]
    parameter_values = {}

    for parameter_name in parameter_names:
        if parameter_name == "rho":
            min_value = MIN_EVAPORATION
            max_value = MAX_EVAPORATION
        else:
            min_value = MIN_ANT_WEIGHT
            max_value = MAX_ANT_WEIGHT

        parameter_values[parameter_name] = parse_float_values(
            input(f"Значення {parameter_name} через кому [{min_value}..{max_value}]: ")
        )
        parameter_values[parameter_name] = filter_values_in_range(
            parameter_values[parameter_name],
            min_value,
            max_value,
            parameter_name
        )

        if not parameter_values[parameter_name]:
            print("Потрібно ввести хоча б одне значення.")
            return

    print("\nДослідження впливу параметрів:", ", ".join(parameter_names))
    print("-" * 100)
    plot_labels = []
    plot_values = []
    plot_times = []

    if len(parameter_names) == 1:
        experiments = [(parameter_values[parameter_names[0]][i], None)
                       for i in range(len(parameter_values[parameter_names[0]]))]
    else:
        experiments = []
        for first_value in parameter_values[parameter_names[0]]:
            for second_value in parameter_values[parameter_names[1]]:
                experiments.append((first_value, second_value))

    experiment_configs = []

    for first_value, second_value in experiments:
        current_values = {
            "alpha": alpha,
            "beta": beta,
            "gamma": gamma,
            "rho": rho
        }

        current_values[parameter_names[0]] = first_value

        if second_value is not None:
            current_values[parameter_names[1]] = second_value

        if second_value is None:
            experiment_label = f"{parameter_names[0]}={first_value}"
        else:
            experiment_label = (
                f"{parameter_names[0]}={first_value}; "
                f"{parameter_names[1]}={second_value}"
            )

        experiment_configs.append({
            "label": experiment_label,
            "parameters": current_values,
            "values": [],
            "times": []
        })

    for _ in range(count):
        data = generate_task_for_experiment(n, d, L)

        for config in experiment_configs:
            current_values = config["parameters"]
            start_time = time.time()
            _, ant_value = ant_colony_algorithm_for_experiment(
                data,
                I,
                M,
                current_values["alpha"],
                current_values["beta"],
                current_values["gamma"],
                current_values["rho"]
            )
            ant_time = time.time() - start_time
            config["values"].append(ant_value)
            config["times"].append(ant_time)

    for config in experiment_configs:
        experiment_label = config["label"]
        ant_values = config["values"]
        ant_times = config["times"]

        print(experiment_label)
        print_average_result("Мурашиний алгоритм", ant_values, ant_times)
        print("-" * 100)
        plot_labels.append(experiment_label)
        plot_values.append(average(ant_values))
        plot_times.append(average(ant_times))

    show_parameter_bar_plots(
        "Вплив параметрів мурашиного алгоритму",
        plot_labels,
        plot_values,
        plot_times
    )

def run_experiments():
    print("\nПроведення експериментів")

    print("1 - Порівняння алгоритмів за впливом розмірності задачі")
    print("2 - Дослідження впливу кількості ітерацій I")
    print("3 - Дослідження впливу параметрів мурашиного алгоритму")
    experiment_choice = input("Ваш вибір: ")

    if experiment_choice == "1":
        n_from = int(input("Розмірність від: "))
        n_to = int(input("Розмірність до: "))
        step = int(input("Крок: "))
        n = None
    elif experiment_choice in {"2", "3"}:
        n = int(input("Розмірність задачі n: "))
        n_from = n_to = step = None
    else:
        print("Невірний вибір.")
        return

    count = int(input("Кількість ІЗ для кожного набору параметрів: "))
    d = float(input("Щільність графа d: "))
    L = float(input("Довжина маршруту L: "))

    print("\nПараметри мурашиного алгоритму для експериментів")
    if experiment_choice in {"1", "3"}:
        I = input_int_in_range("Кількість ітерацій Imax", MIN_ITERATIONS, MAX_ITERATIONS)
    else:
        I = None

    M = input_int_in_range("Кількість мурах M", MIN_ANTS, MAX_ANTS)
    alpha = input_float_in_range("alpha", MIN_ANT_WEIGHT, MAX_ANT_WEIGHT)
    beta = input_float_in_range("beta", MIN_ANT_WEIGHT, MAX_ANT_WEIGHT)
    gamma = input_float_in_range("gamma", MIN_ANT_WEIGHT, MAX_ANT_WEIGHT)
    rho = input_float_in_range("rho", MIN_EVAPORATION, MAX_EVAPORATION)
    params = (I, M, alpha, beta, gamma, rho)

    if experiment_choice == "1":
        compare_algorithms_by_dimension(n_from, n_to, step, count, d, L, params)
    elif experiment_choice == "2":
        study_iteration_count(n, count, d, L, M, alpha, beta, gamma, rho)
    elif experiment_choice == "3":
        study_ant_parameter(n, count, d, L, I, M, alpha, beta, gamma, rho)
