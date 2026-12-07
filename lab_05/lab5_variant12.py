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
