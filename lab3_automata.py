
import random
import time


EVENTS = ["c1", "c2", "c5", "cancel"]
COIN_VALUE = {"c1": 1, "c2": 2, "c5": 5}
PRICE = 4  
WAIT_STATES = ["S0", "S1", "S2", "S3"]


def transition(sum_state, event):
   
    s = int(sum_state[1])
    if event == "cancel":
        return 0, "refund", s
    total = s + COIN_VALUE[event]
    if total >= PRICE:
        return 0, "give", total - PRICE
    return total, "wait", 0


class MealyMachine:


    def __init__(self):
        self.state = "S0"

    def process(self, event):
        next_wait, kind, money = transition(self.state, event)
        if kind == "give":
            action = f"Выдать товар, сдача {money} руб"
        elif kind == "refund":
            action = f"Вернуть {money} руб"
        else:
            action = f"Внесено {next_wait} руб"
        self.state = f"S{next_wait}"
        return action




class MooreMachine:

    def __init__(self):
        self.state = "S0"

    def step(self, event):
        st = self.state
        if st.startswith("S"):
            next_wait, kind, money = transition(st, event)
            if kind == "give":
                self.state = f"G{money}"
            elif kind == "refund":
                self.state = f"R{money}" if money > 0 else "S0"
            else:
                self.state = f"S{next_wait}"
        else:
            if event == "cancel":
                self.state = "S0"
            else:
                next_wait, kind, money = transition("S0", event)
                if kind == "give":
                    self.state = f"G{money}"
                else:
                    self.state = f"S{next_wait}"

    def get_output(self):
        """Возвращает действие, зависящее только от текущего состояния."""
        st = self.state
        if st.startswith("S"):
            return f"Внесено {st[1]} руб, ожидание"
        if st.startswith("G"):
            return f"Выдать товар, сдача {st[1]} руб"
        return f"Вернуть {st[1]} руб"

    def process(self, event):
        """Для честного сравнения с Мили: переход + выход за один вызов."""
        self.step(event)
        return self.get_output()



def benchmark(n=10_000, seed=42):
    random.seed(seed)
    sequence = [random.choice(EVENTS) for _ in range(n)]

    moore = MooreMachine()
    mealy = MealyMachine()

    t0 = time.perf_counter()
    for ev in sequence:
        moore.process(ev)
    t_moore = time.perf_counter() - t0

    t0 = time.perf_counter()
    for ev in sequence:
        mealy.process(ev)
    t_mealy = time.perf_counter() - t0

    print(f"Событий: {n}")
    print(f"Мур:  {t_moore*1000:.2f} мс")
    print(f"Мили: {t_mealy*1000:.2f} мс")
    if t_mealy < t_moore:
        print(f"Быстрее: автомат Мили (на {t_moore/t_mealy - 1:.0%})")
    else:
        print(f"Быстрее: автомат Мура (на {t_mealy/t_moore - 1:.0%})")


class TuringMachine:

    def __init__(self, tape):
        self.tape = list(tape) + ["_"] 
        self.head = 0               
        self.state = 0          
        self.halted = False

    def step(self):

        if self.halted:
            return
        if self.head >= len(self.tape):
            self.tape.append("_")  
        symbol = self.tape[self.head]
        if symbol == "_":

            self.tape[self.head] = "R"
            self.head += 1
            if self.head >= len(self.tape):
                self.tape.append("_")
            self.tape[self.head] = str(self.state)
            self.halted = True
            return
        coin = int(symbol)             
        total = self.state + coin
        if total >= PRICE:

            self.tape[self.head] = "T"
            self.head += 1
            self.tape[self.head] = str(total - PRICE) 
            self.halted = True
        else:
            self.tape[self.head] = "X"  
            self.state = total         
            self.head += 1

    def run(self, trace=True):
        steps = 0
        while not self.halted:
            self.step()
            steps += 1
        if trace:
            print("Лента после работы:", "".join(self.tape).rstrip("_"),
                  f"(тактов: {steps})")


def demo():
    print("=== Автомат Мили ===")
    m = MealyMachine()
    for ev in ["c2", "c5", "c5", "c1", "c2", "cancel"]:
        print(f"{ev:>6} -> {m.process(ev)}")

    print("\n=== Автомат Мура ===")
    g = MooreMachine()
    print(f"старт -> {g.get_output()}")
    for ev in ["c2", "c5", "c5", "c1", "c2", "cancel"]:
        print(f"{ev:>6} -> {g.process(ev)}")

    print("\n=== Сравнение производительности ===")
    benchmark()

    print("\n=== Машина Тьюринга ===")
    for tape in [["1", "2", "5"], ["2", "1"], ["5"]]:
        print(f"Лента до работы:  {''.join(tape)}")
        TuringMachine(tape).run()


if __name__ == "__main__":
    demo()
