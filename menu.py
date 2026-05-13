from algorithms import print_solutions, solve_task
from experiments import run_experiments
from task_io import (
    edit_task,
    generate_task,
    input_task_manually,
    print_task,
    read_task_from_file,
    save_task_to_file,
)

task_data = None


def input_task_menu():
    print("\nВведення даних задачі")
    print("1 - Ввести дані самостійно")
    print("2 - Зчитати з файлу")
    print("3 - Згенерувати випадково")

    choice = input("Ваш вибір: ")

    if choice == "1":
        return input_task_manually()
    elif choice == "2":
        return read_task_from_file()
    elif choice == "3":
        return generate_task()
    else:
        print("Невірний вибір.")
        return None

def main_menu():
    global task_data

    while True:
        print("\n" + "-" * 40)
        print("Головне меню")

        if task_data is None:
            print("Немає даних.")
        else:
            print("Задача задана.")

        print("1 - Введення даних задачі")
        print("2 - Розв’язати задачу всіма розробленими алгоритмами")
        print("3 - Провести експерименти")
        print("4 - Вивести дані задачі")
        print("5 - Вивести розв’язки задачі")
        print("6 - Редагувати дані задачі")
        print("7 - Зберегти дані задачі у файл")
        print("0 - Завершити роботу")
        print("-" * 40)

        choice = input("Ваш вибір: ")

        if choice == "1":
            new_data = input_task_menu()

            if new_data is not None:
                task_data = new_data
                print("Задача задана.")

        elif choice == "2":
            if task_data is None:
                print("Спочатку потрібно задати дані задачі.")
            else:
                solve_task(task_data)

        elif choice == "3":
            run_experiments()

        elif choice == "4":
            if task_data is None:
                print("Немає даних задачі.")
            else:
                print_task(task_data)

        elif choice == "5":
            print_solutions()

        elif choice == "6":
            if task_data is None:
                print("Немає даних задачі для редагування.")
            else:
                edit_task(task_data)

        elif choice == "7":
            if task_data is None:
                print("Немає даних для збереження.")
            else:
                save_task_to_file(task_data)

        elif choice == "0":
            print("Роботу завершено.")
            break

        else:
            print("Невірний вибір. Спробуйте ще раз.")


main_menu()
