#используемые библиотеки
import functools
import random
import string

#наши переменные
TABLE_SIZE = 67 #число ячеек
STR_SIZE = 7 #длина строки

#хеш-функция(DJB2)
def my_hash(text, num):
    h = 5381
    for char in text:
        h = (h * 33 + ord(char)) & 0xFFFFFFFF
    return h % num

#хеш-таблица с цепочками
class HashTable:
# создание таблицы
    def __init__(self, size):
        self.size = size
        self.buckets = [[] for _ in range(size)]
        self._ind = 0
#добавляем ключ
    def insert(self, key):
        ind = my_hash(key, self.size)
        if key not in self.buckets[ind]:
            self.buckets[ind].append(key)
#вызывается при "key in table"
    def __contains__(self, key):
        ind = my_hash(key, self.size)
        return key in self.buckets[ind]
#вызывается при "for x in table" и list(table)
    def __iter__(self):
        self._ind = 0
        return self
#следующее значение
    def __next__(self):
        if self._ind >= self.size:
            raise StopIteration
        length = len(self.buckets[self._ind])
        self._ind += 1
        return length

#генератор случайной строки
def random_str(num):
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choice(alphabet) for _ in range(num))


#Тесты
random.seed(2026) #если необходимо, что бы результат сохранялся, используем сид

my_table = HashTable(TABLE_SIZE) #пустая таблица
str_set = set() #чтобы строки не повторялись
while len(str_set) < TABLE_SIZE ** 2:
    str_set.add(random_str(STR_SIZE)) #добавляем случайную строку(пока не набрали N^2)
for elem in str_set:
    my_table.insert(elem) #кладем каждую строку в таблицу
#Поиск значений
lengths = list(my_table) #длины цепочек по ячейкам
total_items = sum(lengths) #всего строк
ideal = total_items / TABLE_SIZE #идеальное среднее
min_len = min(lengths) # мин
max_len = max(lengths) # макс
empty_buckets = lengths.count(0) #пустые ячейки
deviation = (functools.reduce(
    lambda acc, cur: acc + (cur - ideal) ** 2,
    lengths,
    0.0
) / TABLE_SIZE) ** 0.5 #СКО
#Вывод значений
print(f"Размер таблицы (N): {TABLE_SIZE}, всего строк (N^2): {total_items}")
print(f"Длины цепочек по ячейкам:\n{lengths}")
print(f"Идеальное среднее: {ideal:.1f}")
print(f"Min / Max длина цепочки: {min_len} / {max_len}")
print(f"Пустых ячеек: {empty_buckets}")
print(f"СКО от среднего: {deviation:.5f}")
