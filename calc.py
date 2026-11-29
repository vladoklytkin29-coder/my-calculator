import math
import os
import re
import sys
import random
import statistics
from fractions import Fraction

# ---------- Настройки ----------
USE_COLORS = True  # Поставь False, если консоль не поддерживает цвета
HISTORY_FILE = "calculator_history.txt"

# Включить ANSI на Windows 10+
if USE_COLORS and os.name == "nt":
    try:
        os.system("")
    except Exception:
        pass


class C:
    """ANSI-цвета. Все поля пустые, если USE_COLORS = False."""
    if USE_COLORS:
        R   = "\033[0m"
        B   = "\033[1m"
        DIM = "\033[2m"
        RED = "\033[91m"
        GRN = "\033[92m"
        YEL = "\033[93m"
        BLU = "\033[94m"
        MAG = "\033[95m"
        CYN = "\033[96m"
        WHT = "\033[97m"
        GRY = "\033[90m"
    else:
        R = B = DIM = RED = GRN = YEL = BLU = MAG = CYN = WHT = GRY = ""


def flex(func):
    """Функция принимает и кортеж аргументов, и один список."""
    def wrapper(*args):
        if len(args) == 1 and isinstance(args[0], (list, tuple)):
            return func(args[0])
        return func(args)
    return wrapper


class ConsoleCalculator:
    def __init__(self):
        self.memory = 0
        self.history = []
        self.angle_mode = "DEG"
        self.variables = {}
        self.ans = None

    # ---------- Утилиты ----------
    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear")

    def banner(self):
        print(C.CYN + "=" * 62 + C.R)
        print(C.B + C.CYN + "    Добро пожаловать в Calculator v9.86" + C.R)
        print(C.CYN + "=" * 62 + C.R)
        print(C.GRY + "  Пример: 2 + 3 * 4   |   sin(30) + sqrt(16)" + C.R)
        print(C.GRY + "  Команды: help, history, save, load, mode, about, exit" + C.R)
        print(C.CYN + "=" * 62 + C.R)

    # ---------- История: сохранение / загрузка ----------
    def save_history(self, filename=None):
        filename = filename or HISTORY_FILE
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write("\n".join(self.history))
            print(C.GRN + f"История сохранена в '{filename}' ({len(self.history)} записей)." + C.R)
        except Exception as e:
            print(C.RED + f"Не удалось сохранить: {e}" + C.R)

    def load_history(self, filename=None):
        filename = filename or HISTORY_FILE
        if not os.path.exists(filename):
            print(C.RED + f"Файл '{filename}' не найден." + C.R)
            return
        try:
            with open(filename, "r", encoding="utf-8") as f:
                self.history = [line.rstrip("\n") for line in f if line.strip()]
            print(C.GRN + f"Загружено записей: {len(self.history)}" + C.R)
        except Exception as e:
            print(C.RED + f"Не удалось загрузить: {e}" + C.R)

    # ---------- Справка ----------
    def show_help(self, category=None):
        cats = {
            "ops": ("ОПЕРАТОРЫ", [
                "+  -  *  /  //  %  **  ( )",
                "^  =  то же, что **",
            ]),
            "math": ("МАТЕМАТИКА", [
                "sqrt(x), cbrt(x), abs(x), factorial(x)",
                "log(x)=ln, log10(x), log2(x), exp(x)",
                "hypot(x, y), gcd(a, b), lcm(a, b)",
                "comb(n, k), perm(n, k)",
                "ceil(x), floor(x), trunc(x), round(x, n)",
                "hex(x), bin(x), oct(x) - системы счисления",
            ]),
            "trig": ("ТРИГОНОМЕТРИЯ", [
                "sin, cos, tan, asin, acos, atan",
                "sinh, cosh, tanh - гиперболические",
                "degrees(x), radians(x) - перевод углов",
            ]),
            "const": ("КОНСТАНТЫ", [
                "pi, e, tau (=2pi), inf, phi (золотое сечение)",
            ]),
            "stat": ("СТАТИСТИКА", [
                "mean(...), median(...), stdev(...)",
                "sum(...), min(...), max(...)",
                "Пример: mean(1, 2, 3, 4)  или  mean([1, 2, 3, 4])",
            ]),
            "rand": ("СЛУЧАЙНЫЕ ЧИСЛА", [
                "random()        - число от 0 до 1",
                "randint(a, b)   - целое от a до b",
                "choice(...)     - случайный элемент",
            ]),
            "frac": ("ДРОБИ", [
                "F(n, d) - дробь, например F(1, 3)",
                "Работают обычные операции: F(1, 3) + F(1, 6) = 1/2 (0.5)",
            ]),
            "vars": ("ПЕРЕМЕННЫЕ", [
                "x = 5      - задать переменную",
                "ans        - последний результат",
                "vars       - список всех переменных",
                "del x      - удалить переменную",
            ]),
            "mem": ("ПАМЯТЬ", [
                "M+   M-    - добавить / вычесть последний результат",
                "MR         - показать память",
                "MC         - очистить память",
            ]),
            "sys": ("СИСТЕМНЫЕ КОМАНДЫ", [
                "help [раздел]  - справка (ops/math/trig/const/stat/rand/frac/vars/mem/sys)",
                "history        - история вычислений",
                "save [файл]    - сохранить историю",
                "load [файл]    - загрузить историю",
                "clear          - очистить экран и историю",
                "mode           - переключить DEG/RAD",
                "about          - о программе",
                "exit / quit / q - выход",
            ]),
        }

        print()
        print(C.CYN + "=" * 62 + C.R)
        print(C.B + "  СПРАВКА" + C.R)
        print(C.CYN + "=" * 62 + C.R)

        if category and category in cats:
            title, lines = cats[category]
            print(C.YEL + f"\n  {title}" + C.R)
            for ln in lines:
                print(C.WHT + "    " + ln + C.R)
        else:
            for key, (title, lines) in cats.items():
                print(C.YEL + f"\n  {title}" + C.R)
                for ln in lines:
                    print(C.WHT + "    " + ln + C.R)
            print()
            print(C.GRY + "  Подробнее: help <раздел>, например: help trig" + C.R)
        print(C.CYN + "=" * 62 + C.R)
        print()

    def show_about(self):
        print()
        print(C.CYN + "=" * 62 + C.R)
        print(C.B + "  О ПРОГРАММЕ" + C.R)
        print(C.CYN + "=" * 62 + C.R)
        print(C.WHT + "  Calculator v9.86" + C.R)
        print(C.WHT + "  Консольный калькулятор написанный на Python разработчиком w1n." + C.R)
        print(C.WHT + f"  Версия Python {sys.version.split()[0]}   |   Платформа: {sys.platform}" + C.R)
        print(C.CYN + "=" * 62 + C.R)
        print()

    # ---------- Безопасное вычисление ----------
    def safe_eval(self, expr):
        if self.angle_mode == "DEG":
            trig = {
                "sin": lambda x: math.sin(math.radians(x)),
                "cos": lambda x: math.cos(math.radians(x)),
                "tan": lambda x: math.tan(math.radians(x)),
                "asin": lambda x: math.degrees(math.asin(x)),
                "acos": lambda x: math.degrees(math.acos(x)),
                "atan": lambda x: math.degrees(math.atan(x)),
            }
        else:
            trig = {
                "sin": math.sin, "cos": math.cos, "tan": math.tan,
                "asin": math.asin, "acos": math.acos, "atan": math.atan,
            }

        env = {
            # базовые
            "sqrt": math.sqrt,
            "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
            "abs": abs,
            "factorial": lambda x: math.factorial(int(x)),
            "log": math.log,
            "log10": math.log10,
            "log2": math.log2,
            "exp": math.exp,
            "hypot": math.hypot,
            "gcd": math.gcd,
            "lcm": getattr(math, "lcm", lambda a, b: abs(a * b) // math.gcd(a, b) if a and b else 0),
            "comb": math.comb,
            "perm": math.perm,
            "degrees": math.degrees,
            "radians": math.radians,
            "ceil": math.ceil,
            "floor": math.floor,
            "trunc": math.trunc,
            "round": round,
            "hex": hex,
            "bin": bin,
            "oct": oct,

            # гиперболические
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,

            # константы
            "pi": math.pi,
            "e": math.e,
            "tau": math.tau,
            "inf": math.inf,
            "phi": (1 + 5 ** 0.5) / 2,

            # статистика
            "mean":   flex(statistics.mean),
            "median": flex(statistics.median),
            "stdev":  flex(statistics.stdev),
            "sum":    flex(sum),
            "min":    min,
            "max":    max,

            # случайные
            "random": random.random,
            "randint": random.randint,
            "choice": random.choice,

            # дроби
            "F": Fraction,

            # последний результат
            "ans": self.ans if self.ans is not None else 0,

            "__builtins__": {},
        }
        env.update(trig)
        env.update(self.variables)

        expr = expr.replace("^", "**")
        return eval(expr, env)

    # ---------- Форматирование ----------
    def format_result(self, result):
        if isinstance(result, Fraction):
            if result.denominator == 1:
                return str(result.numerator)
            return f"{result.numerator}/{result.denominator} ({float(result):.6g})"
        if isinstance(result, complex):
            return str(result)
        if isinstance(result, float):
            if result.is_integer() and abs(result) < 1e15:
                return str(int(result))
            return str(round(result, 10))
        return str(result)

    # ---------- Основной цикл ----------
    def run(self):
        self.clear_screen()
        self.banner()

        while True:
            try:
                prompt = f"\n{C.CYN}[{self.angle_mode}]{C.R} >>> "
                user_input = input(prompt).strip()
                if not user_input:
                    continue

                cmd = user_input.lower()

                # ----- exit -----
                if cmd in ("exit", "quit", "q"):
                    print(C.YEL + "Программа успешно завершила свою работу." + C.R)
                    break

                # ----- help [раздел] -----
                if cmd.startswith("help"):
                    parts = user_input.split(maxsplit=1)
                    category = parts[1].lower() if len(parts) > 1 else None
                    self.show_help(category)
                    continue

                # ----- about -----
                if cmd == "about":
                    self.show_about()
                    continue

                # ----- history -----
                if cmd == "history":
                    if not self.history:
                        print(C.GRY + "История пуста." + C.R)
                    else:
                        print(C.CYN + "\n--- ИСТОРИЯ ---" + C.R)
                        start = max(0, len(self.history) - 30)
                        if start > 0:
                            print(C.GRY + f"... (последние 30 из {len(self.history)})" + C.R)
                        for i, h in enumerate(self.history[start:], start + 1):
                            print(C.WHT + f"  {i}. {h}" + C.R)
                        print(C.CYN + "---------------" + C.R)
                    continue

                # ----- save / load -----
                if cmd.startswith("save"):
                    parts = user_input.split(maxsplit=1)
                    fname = parts[1].strip() if len(parts) > 1 else None
                    self.save_history(fname)
                    continue

                if cmd.startswith("load"):
                    parts = user_input.split(maxsplit=1)
                    fname = parts[1].strip() if len(parts) > 1 else None
                    self.load_history(fname)
                    continue

                # ----- clear -----
                if cmd == "clear":
                    self.history.clear()
                    self.clear_screen()
                    self.banner()
                    print(C.GRN + "История и экран очищены." + C.R)
                    continue

                # ----- mode -----
                if cmd == "mode":
                    self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
                    print(C.YEL + f"Режим углов: {self.angle_mode}" + C.R)
                    continue

                # ----- память -----
                if cmd == "mem":
                    print(C.YEL + f"Память: {self.memory}" + C.R)
                    continue

                if cmd == "mc":
                    self.memory = 0
                    print(C.GRN + "Память очищена." + C.R)
                    continue

                if cmd == "mr":
                    print(C.YEL + f"Память: {self.memory}" + C.R)
                    continue

                if cmd in ("m+", "m-"):
                    if self.ans is None:
                        print(C.RED + "Нет предыдущего результата." + C.R)
                        continue
                    try:
                        val = float(self.ans)
                    except (ValueError, TypeError):
                        print(C.RED + "Последний результат не число." + C.R)
                        continue
                    self.memory += val if cmd == "m+" else -val
                    print(C.YEL + f"Память: {self.memory}" + C.R)
                    continue

                # ----- переменные -----
                if cmd == "vars":
                    if not self.variables:
                        print(C.GRY + "Переменных нет." + C.R)
                    else:
                        print(C.CYN + "\n--- ПЕРЕМЕННЫЕ ---" + C.R)
                        for name, val in sorted(self.variables.items()):
                            print(C.WHT + f"  {name} = {self.format_result(val)}" + C.R)
                        print(C.CYN + "------------------" + C.R)
                    continue

                if cmd.startswith("del "):
                    name = user_input[4:].strip()
                    if name in self.variables:
                        del self.variables[name]
                        print(C.GRN + f"Переменная '{name}' удалена." + C.R)
                    else:
                        print(C.RED + f"Переменная '{name}' не найдена." + C.R)
                    continue

                # ----- присваивание переменной -----
                m = re.match(r"^([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*(.+)$", user_input)
                if m and not m.group(2).startswith("="):
                    name, expr = m.group(1), m.group(2).strip()
                    try:
                        result = self.safe_eval(expr)
                        self.variables[name] = result
                        self.ans = result
                        print(C.GRN + f"OK: {name} = {self.format_result(result)}" + C.R)
                    except ZeroDivisionError:
                        print(C.RED + "Деление на ноль!" + C.R)
                    except Exception as e:
                        print(C.RED + f"Ошибка: {e}" + C.R)
                    continue

                # ----- обычное вычисление -----
                try:
                    result = self.safe_eval(user_input)
                    self.ans = result
                    fmt = self.format_result(result)
                    self.history.append(f"{user_input} = {fmt}")
                    print(C.GRN + f"= {fmt}" + C.R)
                except ZeroDivisionError:
                    print(C.RED + "Деление на ноль!" + C.R)
                except ValueError as e:
                    print(C.RED + f"Математическая ошибка: {e}" + C.R)
                except SyntaxError:
                    print(C.RED + "Синтаксическая ошибка в выражении." + C.R)
                except NameError as e:
                    print(C.RED + f"Неизвестное имя: {e}" + C.R)
                except Exception as e:
                    print(C.RED + f"Ошибка: {e}" + C.R)

            except KeyboardInterrupt:
                print(C.YEL + "\nПрервано пользователем." + C.R)
                break
            except EOFError:
                break


if __name__ == "__main__":
    calc = ConsoleCalculator()
    calc.run()