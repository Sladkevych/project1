import json
import os
from datetime import datetime, date, timedelta

FILE_NAME = "events.json"


def load_events():
    if not os.path.exists(FILE_NAME):
        return []
    with open(FILE_NAME, "r", encoding="utf-8") as file:
        return json.load(file)


def save_events(events):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(events, file, indent=4, ensure_ascii=False)


def get_next_id(events):
    if not events:
        return 1
    return max(event["id"] for event in events) + 1


def show_help():
    print("""
Доступні команди:
help      - допомога
add       - додати подію
show      - показати всі події
week      - події на поточний тиждень
date      - події на конкретну дату
period    - події за період
category  - події за категорією
search    - пошук за словом
edit      - редагувати подію
delete    - видалити подію
today     - події на сьогодні
tomorrow  - події на завтра
next      - найближча подія
exit      - вийти
""")


def print_event(event):
    print(f'{event["id"]}. {event["title"]} | {event["date"]} '
          f'{event["start_time"]}-{event["end_time"]} | {event["category"]}')


def show_events(events):
    if not events:
        print("Подій немає.")
        return
    for event in events:
        print_event(event)


def parse_datetime(event):
    return datetime.strptime(event["date"] + " " + event["start_time"], "%Y-%m-%d %H:%M")


def has_conflict(events, new_date, new_start, new_end, ignore_id=None):
    new_start_dt = datetime.strptime(new_date + " " + new_start, "%Y-%m-%d %H:%M")
    new_end_dt = datetime.strptime(new_date + " " + new_end, "%Y-%m-%d %H:%M")

    for event in events:
        if ignore_id is not None and event["id"] == ignore_id:
            continue

        if event["date"] == new_date:
            old_start = datetime.strptime(event["date"] + " " + event["start_time"], "%Y-%m-%d %H:%M")
            old_end = datetime.strptime(event["date"] + " " + event["end_time"], "%Y-%m-%d %H:%M")

            if new_start_dt < old_end and new_end_dt > old_start:
                return True

    return False


def add_event(events):
    title = input("Назва події: ")
    event_date = input("Дата (YYYY-MM-DD): ")
    start_time = input("Час початку (HH:MM): ")
    end_time = input("Час завершення (HH:MM): ")
    category = input("Категорія або опис: ")

    if has_conflict(events, event_date, start_time, end_time):
        print("Увага! Є конфлікт з іншою подією.")

    event = {
        "id": get_next_id(events),
        "title": title,
        "date": event_date,
        "start_time": start_time,
        "end_time": end_time,
        "category": category
    }

    events.append(event)
    save_events(events)
    print("Подію додано.")


def events_on_date(events):
    target_date = input("Введіть дату (YYYY-MM-DD): ")
    found = [event for event in events if event["date"] == target_date]
    show_events(found)


def events_in_period(events):
    start = input("Початкова дата (YYYY-MM-DD): ")
    end = input("Кінцева дата (YYYY-MM-DD): ")

    found = [
        event for event in events
        if start <= event["date"] <= end
    ]

    show_events(found)


def events_by_category(events):
    category = input("Введіть категорію: ").lower()
    found = [
        event for event in events
        if event["category"].lower() == category
    ]

    show_events(found)


def search_events(events):
    word = input("Введіть слово для пошуку: ").lower()
    found = [
        event for event in events
        if word in event["title"].lower() or word in event["category"].lower()
    ]

    show_events(found)


def events_this_week(events):
    today = date.today()
    start_week = today - timedelta(days=today.weekday())
    end_week = start_week + timedelta(days=6)

    found = []
    for event in events:
        event_day = datetime.strptime(event["date"], "%Y-%m-%d").date()
        if start_week <= event_day <= end_week:
            found.append(event)

    show_events(found)


def events_today(events):
    today_str = date.today().strftime("%Y-%m-%d")
    found = [event for event in events if event["date"] == today_str]
    show_events(found)


def events_tomorrow(events):
    tomorrow_str = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")
    found = [event for event in events if event["date"] == tomorrow_str]
    show_events(found)


def nearest_event(events):
    now = datetime.now()

    future_events = [
        event for event in events
        if parse_datetime(event) >= now
    ]

    if not future_events:
        print("Найближчих подій немає.")
        return

    nearest = min(future_events, key=parse_datetime)
    print("Найближча подія:")
    print_event(nearest)


def edit_event(events):
    show_events(events)

    try:
        event_id = int(input("Введіть ID події для редагування: "))
    except ValueError:
        print("Невірний ID.")
        return

    for event in events:
        if event["id"] == event_id:
            print("Залиште поле порожнім, якщо не хочете змінювати.")

            new_title = input("Нова назва: ")
            new_date = input("Нова дата (YYYY-MM-DD): ")
            new_start = input("Новий час початку (HH:MM): ")
            new_end = input("Новий час завершення (HH:MM): ")
            new_category = input("Нова категорія: ")

            final_title = new_title if new_title else event["title"]
            final_date = new_date if new_date else event["date"]
            final_start = new_start if new_start else event["start_time"]
            final_end = new_end if new_end else event["end_time"]
            final_category = new_category if new_category else event["category"]

            if has_conflict(events, final_date, final_start, final_end, ignore_id=event_id):
                print("Увага! Після редагування буде конфлікт з іншою подією.")

            event["title"] = final_title
            event["date"] = final_date
            event["start_time"] = final_start
            event["end_time"] = final_end
            event["category"] = final_category

            save_events(events)
            print("Подію оновлено.")
            return

    print("Подію з таким ID не знайдено.")


def delete_event(events):
    show_events(events)

    try:
        event_id = int(input("Введіть ID події для видалення: "))
    except ValueError:
        print("Невірний ID.")
        return

    for event in events:
        if event["id"] == event_id:
            events.remove(event)
            save_events(events)
            print("Подію видалено.")
            return

    print("Подію з таким ID не знайдено.")


def main():
    events = load_events()

    print("Вітаю! Це бот 'Організатор подій'.")
    print("Введіть 'help', щоб побачити список команд.")

    while True:
        command = input("\nВведіть команду: ").lower()

        if command == "help":
            show_help()
        elif command == "add":
            add_event(events)
        elif command == "show":
            show_events(events)
        elif command == "week":
            events_this_week(events)
        elif command == "date":
            events_on_date(events)
        elif command == "period":
            events_in_period(events)
        elif command == "category":
            events_by_category(events)
        elif command == "search":
            search_events(events)
        elif command == "edit":
            edit_event(events)
        elif command == "delete":
            delete_event(events)
        elif command == "today":
            events_today(events)
        elif command == "tomorrow":
            events_tomorrow(events)
        elif command == "next":
            nearest_event(events)
        elif command == "exit":
            print("Роботу завершено.")
            break
        else:
            print("Невідома команда. Введіть 'help'.")


main()