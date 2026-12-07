МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ

Федеральное государственное автономное образовательное учреждение высшего образования «Омский государственный технический университет»

Кафедра «Автоматизация и робототехника»

# Отчёт по лабораторной работе № 5

**Дисциплина** — «Программирование на языке Python»

**Тема** — объектно-ориентированное программирование в приложении с оконным интерфейсом

**Вариант 12** — «Парк роботов»

**Разработал** — студент группы УТС-251т Пудов А. В.\
**Проверил** — доц., к. н. Ситников Д. В.

Омск 2026

---

## Цель работы

Освоить инкапсуляцию, наследование и полиморфизм в Python на примере настольного приложения Tkinter для учёта парка роботов.

## Индивидуальное задание

Разработать модель робота с идентификатором, именем, зарядом и статусом, коллекцию роботов с поиском и статистикой, а также класс инспекционного робота с дополнительным полем. В окне приложения реализовать выбор робота, форму добавления с проверкой полей, таблицу статусов и отображение среднего заряда парка. Для дополнительного поля выбрана зона инспекции.

## Диаграмма классов

```mermaid
classDiagram
    class Robot {
        -identifier
        -charge
        +name
        +status
        +identifier()
        +charge()
        +__str__()
    }
    class InspectionRobot {
        +inspection_zone
        +__str__()
    }
    class Fleet {
        -robots
        +robots()
        +add(robot)
        +find(identifier)
        +average_charge()
    }
    class FleetApp {
        +fleet
        +selected_id
        +tree
        -refresh()
        -select(identifier)
        -add_robot()
    }
    Robot <|-- InspectionRobot
    Fleet "1" o-- "0..*" Robot
    FleetApp --> Fleet
    Tk <|-- FleetApp
```

## Макет окна

```text
Парк роботов
┌────────────────────────────────────────────────────────────────┐
│ Робот: [R-02 ▼]                     Средний заряд парка: 70.0 % │
│ [ Индикатор среднего заряда ]                                  │
│                                                                │
│ ID    Имя           Заряд, %  Статус         Зона инспекции    │
│ R-01  Транспортёр   80.0      Готов          —                 │
│ R-02  Инспектор      60.0      На задании     Цех 2             │
│                                                                │
│ Сведения о выбранном роботе                                    │
│                                                                │
│ Добавить робота                                                │
│ [ID] [Имя] [Заряд] [Статус ▼] [Тип ▼] [Зона инспекции]         │
│ [Добавить]                                                     │
│ Сообщение о результате или ошибке                              │
└────────────────────────────────────────────────────────────────┘
```

| Виджет | Назначение |
|---|---|
| `ttk.Combobox` | Выбор робота по ID, статуса и типа нового робота |
| `ttk.Entry` | Ввод ID, имени, заряда и зоны инспекции |
| `ttk.Treeview` | Отображение роботов и их статусов |
| `ttk.Progressbar` | Индикация среднего заряда от 0 до 100 % |
| `ttk.Button` | Добавление робота после проверки полей |
| `ttk.Label` | Сведения о выбранном роботе и сообщения приложения |
| `ttk.Scrollbar` | Прокрутка таблицы |

## Как устроен код

- **Инкапсуляция.** Идентификатор доступен через свойство `identifier`. Свойство `charge` разрешает присваивать только конечные числа от 0 до 100 включительно. `Fleet` хранит роботов в словаре по нормализованному ID и отклоняет повторные идентификаторы.
- **Наследование и полиморфизм.** `InspectionRobot` вызывает конструктор `Robot` через `super()` и проверяет зону инспекции. При вызове `str(robot)` приложение получает строку для конкретного типа. Для инспекционного робота в неё добавляется зона.
- **Статистика.** Средний заряд равен сумме зарядов, делённой на число роботов. Для пустого парка индикатор показывает 0 %.
- **Интерфейс.** `FleetApp` синхронизирует выпадающий список и выбранную строку таблицы. При нажатии «Добавить» окно читает поля, создаёт объект и передаёт его в `Fleet.add()`. Обработчик перехватывает `ValueError` и показывает сообщение в окне. После успешного добавления обновляются таблица и индикатор. Модуль модели можно импортировать и проверять отдельно от Tkinter.

## Листинг программы

Оба файла должны лежать в одном каталоге. Для запуска используется команда `python lab5_variant12.py`.

### fleet.py

```python
import math


class Robot:
    STATUSES = ("Готов", "На задании", "На зарядке")

    def __init__(self, identifier, name, charge, status):
        self._identifier = identifier.strip().upper()
        self.name = name.strip()
        if not self._identifier or not self.name:
            raise ValueError("Укажите идентификатор и имя робота.")
        if status not in self.STATUSES:
            raise ValueError("Выберите допустимый статус.")
        self.charge = charge
        self.status = status

    @property
    def identifier(self):
        return self._identifier

    @property
    def charge(self):
        return self._charge

    @charge.setter
    def charge(self, value):
        if not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError("Заряд должен быть от 0 до 100 %.")
        self._charge = value

    def __str__(self):
        return (
            f"{self.identifier} — {self.name} | "
            f"{self.charge:.1f} % | {self.status}"
        )


class InspectionRobot(Robot):
    def __init__(self, identifier, name, charge, status, inspection_zone):
        super().__init__(identifier, name, charge, status)
        self.inspection_zone = inspection_zone.strip()
        if not self.inspection_zone:
            raise ValueError("Укажите зону инспекции.")

    def __str__(self):
        return f"{super().__str__()} | Зона инспекции: {self.inspection_zone}"


class Fleet:
    def __init__(self):
        self._robots = {}

    @property
    def robots(self):
        return tuple(self._robots.values())

    def add(self, robot):
        if robot.identifier in self._robots:
            raise ValueError(f"Робот с ID {robot.identifier} уже есть в парке.")
        self._robots[robot.identifier] = robot

    def find(self, identifier):
        return self._robots.get(identifier.strip().upper())

    @property
    def average_charge(self):
        if not self._robots:
            return 0.0
        return sum(robot.charge for robot in self._robots.values()) / len(self._robots)
```

### lab5_variant12.py

```python
import tkinter as tk
from tkinter import ttk

from fleet import Fleet, InspectionRobot, Robot


class FleetApp(tk.Tk):
    ROBOT_TYPES = ("Обычный", "Инспекционный")

    def __init__(self, fleet):
        super().__init__()
        self.title("Парк роботов")
        self.minsize(720, 490)
        self.fleet = fleet
        self.selected_id = tk.StringVar()
        self.details = tk.StringVar()
        self.average = tk.StringVar()
        self.average_value = tk.DoubleVar()
        self.feedback = tk.StringVar()
        self.identifier = tk.StringVar()
        self.name = tk.StringVar()
        self.charge = tk.StringVar(value="100")
        self.status = tk.StringVar(value=Robot.STATUSES[0])
        self.robot_type = tk.StringVar(value=self.ROBOT_TYPES[0])
        self.zone = tk.StringVar()
        self._build_widgets()
        self._refresh()

    def _build_widgets(self):
        panel = ttk.Frame(self, padding=16)
        panel.pack(fill="both", expand=True)
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(2, weight=1)

        selector = ttk.Frame(panel)
        selector.grid(row=0, column=0, sticky="ew")
        ttk.Label(selector, text="Робот").pack(side="left", padx=(0, 8))
        self.chooser = ttk.Combobox(
            selector, textvariable=self.selected_id, state="readonly", width=18
        )
        self.chooser.pack(side="left")
        self.chooser.bind("<<ComboboxSelected>>", self._on_choose)
        ttk.Label(selector, textvariable=self.average).pack(side="right")

        ttk.Progressbar(
            panel, orient="horizontal", maximum=100, variable=self.average_value
        ).grid(row=1, column=0, sticky="ew", pady=(8, 8))

        table = ttk.Frame(panel)
        table.grid(row=2, column=0, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        columns = (
            ("id", "ID", 80), ("name", "Имя", 170),
            ("charge", "Заряд, %", 90), ("status", "Статус", 130),
            ("zone", "Зона инспекции", 140),
        )
        self.tree = ttk.Treeview(
            table, columns=[key for key, _, _ in columns],
            show="headings", selectmode="browse", height=7,
        )
        for key, title, width in columns:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, minwidth=65, stretch=key in ("name", "zone"))
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self._on_table_select)
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)
        ttk.Label(panel, textvariable=self.details, wraplength=670).grid(
            row=3, column=0, sticky="ew", pady=(8, 10)
        )

        form = ttk.LabelFrame(panel, text="Добавить робота", padding=10)
        form.grid(row=4, column=0, sticky="ew")
        for column, title, variable in (
            (0, "ID", self.identifier),
            (1, "Имя", self.name),
            (2, "Заряд, %", self.charge),
            (5, "Зона инспекции", self.zone),
        ):
            ttk.Label(form, text=title).grid(row=0, column=column, sticky="w", padx=4)
            entry = ttk.Entry(form, textvariable=variable, width=10)
            entry.grid(row=1, column=column, sticky="ew", padx=4, pady=(4, 8))
            if variable is self.zone:
                self.zone_entry = entry
        for column, title, variable, values in (
            (3, "Статус", self.status, Robot.STATUSES),
            (4, "Тип", self.robot_type, self.ROBOT_TYPES),
        ):
            ttk.Label(form, text=title).grid(row=0, column=column, sticky="w", padx=4)
            combo = ttk.Combobox(
                form, textvariable=variable, values=values, state="readonly", width=13
            )
            combo.grid(row=1, column=column, sticky="ew", padx=4, pady=(4, 8))
            if variable is self.robot_type:
                combo.bind("<<ComboboxSelected>>", self._on_type)
        form.columnconfigure(1, weight=1)
        ttk.Button(form, text="Добавить", command=self._add_robot).grid(
            row=2, column=0, columnspan=2, sticky="w", padx=4
        )
        ttk.Label(panel, textvariable=self.feedback, wraplength=670).grid(
            row=5, column=0, sticky="ew", pady=(8, 0)
        )
        self._on_type()

    def _on_type(self, event=None):
        inspection = self.robot_type.get() == self.ROBOT_TYPES[1]
        self.zone_entry.configure(state="normal" if inspection else "disabled")

    def _refresh(self):
        self.chooser.configure(values=[robot.identifier for robot in self.fleet.robots])
        average = self.fleet.average_charge
        self.average.set(f"Средний заряд парка: {average:.1f} %")
        self.average_value.set(average)
        self.tree.delete(*self.tree.get_children())
        for robot in self.fleet.robots:
            zone = robot.inspection_zone if isinstance(robot, InspectionRobot) else "—"
            self.tree.insert(
                "", "end", iid=robot.identifier,
                values=(robot.identifier, robot.name, f"{robot.charge:.1f}", robot.status, zone),
            )
        if self.fleet.robots:
            self._select(self.selected_id.get() or self.fleet.robots[0].identifier)
        else:
            self.details.set("В парке пока нет роботов.")

    def _select(self, identifier):
        robot = self.fleet.find(identifier)
        if robot is None:
            return
        self.selected_id.set(robot.identifier)
        self.details.set(str(robot))
        if self.tree.selection() != (robot.identifier,):
            self.tree.selection_set(robot.identifier)
            self.tree.see(robot.identifier)

    def _on_choose(self, event):
        self._select(self.selected_id.get())

    def _on_table_select(self, event):
        selection = self.tree.selection()
        if selection:
            self._select(selection[0])

    def _make_robot(self):
        try:
            charge = float(self.charge.get().strip().replace(",", "."))
        except ValueError as error:
            raise ValueError("Введите заряд числом от 0 до 100.") from error
        fields = (self.identifier.get(), self.name.get(), charge, self.status.get())
        if self.robot_type.get() == self.ROBOT_TYPES[1]:
            return InspectionRobot(*fields, self.zone.get())
        return Robot(*fields)

    def _add_robot(self):
        try:
            robot = self._make_robot()
            self.fleet.add(robot)
        except ValueError as error:
            self.feedback.set(f"Ошибка: {error}")
            return
        self.selected_id.set(robot.identifier)
        self._refresh()
        self.feedback.set(f"Добавлен робот {robot.identifier}.")
        self.identifier.set("")
        self.name.set("")
        self.charge.set("100")
        self.zone.set("")


def create_demo_fleet():
    fleet = Fleet()
    fleet.add(Robot("R-01", "Транспортёр", 80, "Готов"))
    fleet.add(InspectionRobot("R-02", "Инспектор", 60, "На задании", "Цех 2"))
    return fleet


def main():
    FleetApp(create_demo_fleet()).mainloop()


if __name__ == "__main__":
    main()
```

## Результаты работы

В штатном сценарии окно сначала показывает двух роботов со средним зарядом 70 %. При выборе `R-02` отображается зона «Цех 2». Затем через форму добавляется инспекционный робот `R-03` с зарядом 95 % и зоной «Цех 3». Новый средний заряд равен `(80 + 60 + 95) / 3 = 78,3 %` после округления.

Проверены значения заряда 0 и 100 %, пустые обязательные поля, отсутствие зоны у инспекционного робота и повторный ID. Приведённый ниже текст получен при проверке виджетов и обработчика кнопки «Добавить».

```text
Запуск приложения
Средний заряд парка: 70.0 %
R-02 — Инспектор | 60.0 % | На задании | Зона инспекции: Цех 2
Добавлен робот R-03.
Средний заряд парка: 78.3 %
Ошибка: Заряд должен быть от 0 до 100 %.
Ошибка: Введите заряд числом от 0 до 100.
Ошибка: Робот с ID R-03 уже есть в парке.
Роботов в таблице: 3
Средний заряд парка: 78.3 %
```

## Вывод

Разработано приложение, которое отображает состав парка и пересчитывает средний заряд при добавлении робота. Проверка свойств и полей формы предотвратила добавление некорректных записей. Единый вызов `str(robot)` вывел сведения о двух типах роботов, включая зону инспекции у класса-потомка.

Источник задания — методические указания к ЛР № 5, разделы 3, 5 и 6, вариант 12 на с. 9.
