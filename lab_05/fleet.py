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
