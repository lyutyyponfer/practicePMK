# стандартные библиотеки
import functools
import random

# переменные
K = 7
J = 3
M = 8192
WARMUP = 200

# создаем генератор с заданным сидом(например, 1234)
def my_prng(seed=1234):
    state = [(seed * (i + 1) + i * i) % M for i in range(K)]
    if state[0] % 2 == 0:
        state[0] += 1

    # функция замыкания
    def next_num():
        nonlocal state
        new = (state[-J] + state[-K]) % M
        state = state[1:] + [new]
        return new * 10 // M

    for _ in range(WARMUP):
        next_num()

    # функция для возвращения состояния
    def get_state():
        return state.copy()

    return next_num, get_state

#функция для reduce
def add_digit(counts, digit):
    counts[digit] += 1
    return counts

#функция высшего порядка
def evaluate(gen, count=10_000):
    numbers = map(lambda _: gen(), range(count))
    counts = functools.reduce(add_digit, numbers, [0] * 10)
    # идеал, сумма квадратов, СКО
    ideal = count / 10
    total = functools.reduce(lambda acc, c: acc + (c - ideal) ** 2, counts, 0)
    sko = (total / 10) ** 0.5
    # вывод
    print("- Частота цифр -")
    for num in range(10):
        print(f"{num}: {counts[num] / count * 100:.2f}%")
    print(f"СКО от N/10: {sko:.2f}")

#Функция для длины периода
def period_detect(seed=1234, max_count=1_000_000):
    gen, get_state = my_prng(seed)
    seen = {tuple(get_state())}
    # делаем не больше 1 миллиона шагов
    for step in range(1, max_count + 1):
        gen()
        s = tuple(get_state())
        if s in seen:
            return step
        seen.add(s)

    return f"больше {max_count}"

#Начальное значение генераторов и вывод
SEED = 1234

print("=== Анализ my_prng ===")
my_gen, _ = my_prng(SEED)
evaluate(my_gen)
print(f"Период: {period_detect(SEED)}")

print("=== Анализ random ===")
random.seed(SEED)
evaluate(lambda: random.randint(0, 9))
