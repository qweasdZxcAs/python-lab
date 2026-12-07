from decimal import Decimal


def pneumatic_drive_move(t_max=5.0, dt=0.1):
    """Возвращает координату штока в мм и статус."""
    # Decimal сохраняет точность при сравнении с лимитом.
    limit = Decimal(str(t_max))
    step = Decimal(str(dt))
    if not limit.is_finite() or limit < 0:
        raise ValueError("Требуется конечное t_max >= 0")
    if not step.is_finite() or step <= 0:
        raise ValueError("Требуется конечное dt > 0")

    # Модель: старт из нуля, скорость 20 мм/с, цель 80 мм.
    speed = Decimal(20)
    target_time = Decimal(80) / speed
    elapsed = Decimal(0)
    status = "Цель достигнута"

    while elapsed < target_time:
        # Ограничиваем последний шаг моментом достижения цели.
        next_time = min(elapsed + step, target_time)
        if next_time > limit:
            status = "Таймаут"
            break
        elapsed = next_time

    return float(speed * elapsed), status


if __name__ == "__main__":
    print("Таймаут пневмопривода | вариант 12")
    cases = [(5.0, 0.1), (2.5, 0.75), (4.0, 0.3)]
    for t_max, dt in cases:
        x, status = pneumatic_drive_move(t_max, dt)
        print(
            f"t_max={t_max:g} с, dt={dt:g} с: "
            f"x={x:.2f} мм, {status}"
        )
