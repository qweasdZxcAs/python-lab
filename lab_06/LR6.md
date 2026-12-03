# Отчёт по лабораторной работе № 6

**Дисциплина** — «Программирование на языке Python»\
**Тема** — инженерные расчёты в Python с использованием SciPy в Jupyter Notebook\
**Вариант 12** — оптимизация распределения масс звеньев манипулятора\
**Выполнил** — студент группы УТС-251т Пудов А. В.

## Физико-математическая постановка задачи

Найти массы звеньев двухзвенного манипулятора, при которых суммарный статический момент в горизонтальном положении минимален. Для анализа допустимой области построить контурную карту целевой функции.

### Математическая модель

$$M_{stat}(m_1,m_2) = m_1g\frac{L_1}{2} + m_2g\left(L_1 + \frac{L_2}{2} + \frac{m_{load}}{m_2}L_2\right) \to \min.$$

- $L_1 = 0{,}5$ м и $L_2 = 0{,}4$ м — длины звеньев.
- $m_{load} = 2{,}0$ кг — масса груза.
- $g = 9{,}81$ м/с² — ускорение свободного падения.

Ограничения модели

- $m_1 + m_2 \ge 4{,}0$ кг — условие конструктивной прочности.
- $m_1 \ge 1{,}5m_2$ — условие баланса жёсткости.
- $m_1 \in [2{,}0, 8{,}0]$ кг и $m_2 \in [1{,}0, 4{,}0]$ кг — границы переменных.

## Ячейка Jupyter Notebook. Модель и оптимизация

```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

# Константы манипулятора
L1 = 0.5       # Длина первого звена, м
L2 = 0.4       # Длина второго звена, м
M_LOAD = 2.0   # Масса груза, кг
G = 9.81       # Ускорение свободного падения, м/с²


def static_moment(masses):
    """Вычисляет суммарный статический момент, Н·м."""
    m1, m2 = masses
    term1 = m1 * G * (L1 / 2.0)
    term2 = m2 * G * (L1 + L2 / 2.0 + M_LOAD / m2 * L2)
    return term1 + term2


bounds = [(2.0, 8.0), (1.0, 4.0)]

# SLSQP принимает ограничения-неравенства вида g(x) >= 0.
constraints = [
    {"type": "ineq", "fun": lambda x: x[0] + x[1] - 4.0},
    {"type": "ineq", "fun": lambda x: x[0] - 1.5 * x[1]},
]

res = minimize(
    fun=static_moment,
    x0=[4.0, 2.0],
    method="SLSQP",
    bounds=bounds,
    constraints=constraints,
)

m1_opt, m2_opt = res.x
m_stat_min = res.fun

print("=== Результаты оптимизации (SLSQP) ===")
print(f"Статус сходимости: {res.message}")
print(f"Оптимальная масса 1-го звена m1*: {m1_opt:.4f} кг")
print(f"Оптимальная масса 2-го звена m2*: {m2_opt:.4f} кг")
print(f"Суммарная масса звеньев (m1* + m2*): {m1_opt + m2_opt:.4f} кг")
print(f"Минимальный статический момент M_stat*: {m_stat_min:.4f} Н*м")
```

### Текстовый вывод ячейки

```text
=== Результаты оптимизации (SLSQP) ===
Статус сходимости: Optimization terminated successfully
Оптимальная масса 1-го звена m1*: 3.0000 кг
Оптимальная масса 2-го звена m2*: 1.0000 кг
Суммарная масса звеньев (m1* + m2*): 4.0000 кг
Минимальный статический момент M_stat*: 22.0725 Н*м
```

## Ячейка Jupyter Notebook. Построение контурной карты

```python
# Строим контурную карту целевой функции.
m1_grid = np.linspace(2.0, 8.0, 300)
m2_grid = np.linspace(1.0, 4.0, 300)
M1, M2 = np.meshgrid(m1_grid, m2_grid)
Z = static_moment([M1, M2])

fig, ax = plt.subplots(figsize=(9, 6))

contour_filled = ax.contourf(M1, M2, Z, levels=25, cmap="viridis", alpha=0.85)
contour_lines = ax.contour(
    M1, M2, Z, levels=12, colors="white", linewidths=0.6
)
ax.clabel(contour_lines, inline=True, fontsize=8, fmt="%.1f")
cbar = fig.colorbar(contour_filled, ax=ax)
cbar.set_label("Статический момент $M_{stat}$, Н·м", fontsize=10)

m2_c1 = 4.0 - m1_grid
m2_c2 = m1_grid / 1.5
ax.plot(m1_grid, m2_c1, "r--", linewidth=2, label="Прочность: $m_1+m_2=4$")
ax.plot(m1_grid, m2_c2, "b-.", linewidth=2, label="Жёсткость: $m_1=1.5m_2$")

feasible_upper = np.minimum(4.0, m2_c2)
feasible_lower = np.maximum(1.0, m2_c1)
ax.fill_between(
    m1_grid, feasible_lower, feasible_upper,
    where=feasible_upper >= feasible_lower,
    color="lime", alpha=0.25, label="Допустимая область",
)
ax.scatter(
    [m1_opt], [m2_opt], color="red", edgecolor="black", s=120, zorder=6,
    label=f"Оптимум ({m1_opt:.2f} кг, {m2_opt:.2f} кг)",
)

ax.set_xlim(2.0, 8.0)
ax.set_ylim(1.0, 4.0)
ax.set_title("Контурная карта статического момента $M_{stat}(m_1, m_2)$", fontsize=12)
ax.set_xlabel("Масса первого звена $m_1$, кг", fontsize=10)
ax.set_ylabel("Масса второго звена $m_2$, кг", fontsize=10)
ax.grid(True, linestyle="--", alpha=0.5)
ax.legend(loc="upper left", fontsize=9)

plt.tight_layout()
plt.show()
```

Код строит линии равного момента, отмечает границы ограничений и выделяет допустимую область. Точка оптимума расположена на пересечении границы минимальной суммарной массы с нижней границей массы второго звена.

## Аналитический вывод

После подстановки параметров целевая функция принимает вид $M_{stat}=9{,}81(0{,}25m_1+0{,}70m_2+0{,}80)$. Момент можно записать через суммарную массу и массу второго звена как $9{,}81[0{,}25(m_1+m_2)+0{,}45m_2+0{,}80]$. Поэтому нижняя оценка достигается при $m_1+m_2=4$ кг и $m_2=1$ кг, если эта точка допустима.

В точке $m_1=3$ кг, $m_2=1$ кг выполняются все ограничения, включая $m_1\ge1{,}5m_2$. Метод SLSQP даёт те же массы и минимальный статический момент **22,0725 Н·м**.
