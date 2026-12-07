from pathlib import Path
from random import shuffle
import tkinter as tk
from tkinter import messagebox, simpledialog


PICTURE = Path(__file__).with_name("picture.png")
TILE_SIZE = 120
MIN_WIDTH = 430
MIN_HEIGHT = 500
HOME_SIZE = "470x530"
CORRECT_ORDER = list(range(9))


class Puzzle:
    def __init__(self, window):
        self.window = window
        self.picture = None
        self.parts = []
        self.buttons = []
        self.order = []
        self.selected = None
        self.moves = 0

        window.title("Пазл")
        window.geometry(HOME_SIZE)
        window.minsize(MIN_WIDTH, MIN_HEIGHT)

        menu = tk.Menu(window)
        game_menu = tk.Menu(menu, tearoff=False)
        game_menu.add_command(label="Новая игра", command=self.new_game)
        game_menu.add_command(label="Подсказка", command=self.show_picture)
        game_menu.add_separator()
        game_menu.add_command(label="Выход", command=window.destroy)
        menu.add_cascade(label="Игра", menu=game_menu)

        size_menu = tk.Menu(menu, tearoff=False)
        size_menu.add_command(label="Задать размер", command=self.change_size)
        size_menu.add_command(label="Вернуть исходный размер", command=self.reset_size)
        menu.add_cascade(label="Окно", menu=size_menu)
        window.config(menu=menu)

        self.counter = tk.Label(window, text="Ходы: 0", font=("Arial", 12))
        self.counter.pack(pady=5)

        board = tk.Frame(window)
        board.pack()
        for index in range(9):
            row, column = divmod(index, 3)
            button = tk.Button(board, state="disabled", padx=0, pady=0,
                               command=lambda index=index: self.select_tile(index))
            button.grid(row=row, column=column, padx=1, pady=1)
            self.buttons.append(button)

        controls = tk.Frame(window)
        controls.pack(pady=8)
        tk.Button(controls, text="Новая игра", command=self.new_game).pack(side="left", padx=4)
        tk.Button(controls, text="Подсказка", command=self.show_picture).pack(side="left", padx=4)
        self.status = tk.Label(window, text="Нажми на два фрагмента, чтобы поменять их местами.")
        self.status.pack()
        self.new_game()

    def load_picture(self):
        try:
            picture = tk.PhotoImage(file=str(PICTURE), master=self.window)
            if (picture.width(), picture.height()) != (360, 360):
                raise ValueError("Нужна картинка размером 360 × 360.")

            parts = []
            for index in range(9):
                row, column = divmod(index, 3)
                x = column * TILE_SIZE
                y = row * TILE_SIZE
                # Вырезаем один квадрат из общей картинки.
                part = picture.copy(from_coords=(x, y, x + TILE_SIZE, y + TILE_SIZE))
                parts.append(part)
        except (OSError, tk.TclError, ValueError):
            messagebox.showerror("Ошибка", "Проверь файл picture.png рядом с main.py.",
                                 parent=self.window)
            return False

        self.picture = picture
        self.parts = parts
        return True

    def new_game(self):
        if not self.parts and not self.load_picture():
            return

        self.order = CORRECT_ORDER.copy()
        while self.order == CORRECT_ORDER:
            shuffle(self.order)

        self.selected = None
        self.moves = 0
        self.status.config(text="Нажми на два фрагмента, чтобы поменять их местами.")
        self.draw_board()

    def draw_board(self):
        self.counter.config(text=f"Ходы: {self.moves}")
        assembled = self.order == CORRECT_ORDER
        for index, button in enumerate(self.buttons):
            button.config(image=self.parts[self.order[index]],
                          relief="sunken" if index == self.selected else "raised",
                          state="disabled" if assembled else "normal")

    def select_tile(self, index):
        if self.selected is None:
            self.selected = index
        elif self.selected == index:
            self.selected = None
        else:
            first = self.selected
            self.order[first], self.order[index] = self.order[index], self.order[first]
            self.selected = None
            self.moves += 1

        self.draw_board()
        if self.order == CORRECT_ORDER:
            self.status.config(text="Пазл собран!")
            messagebox.showinfo("Победа", f"Пазл собран. Ходов: {self.moves}.",
                                 parent=self.window)

    def show_picture(self):
        if self.picture is None and not self.load_picture():
            return

        hint = tk.Toplevel(self.window)
        hint.title("Подсказка")
        hint.transient(self.window)
        tk.Label(hint, image=self.picture).pack(padx=10, pady=10)
        tk.Button(hint, text="Закрыть", command=hint.destroy).pack(pady=(0, 10))
        hint.grab_set()

    def change_size(self):
        value = simpledialog.askstring("Размер окна",
                                       "Введи ширину и высоту через пробел, например 500 550.",
                                       parent=self.window)
        if value is None:
            return

        max_width = self.window.winfo_screenwidth()
        max_height = self.window.winfo_screenheight() - 90
        try:
            width, height = map(int, value.split())
            if not (MIN_WIDTH <= width <= max_width and MIN_HEIGHT <= height <= max_height):
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Неверный размер",
                f"Ширина от {MIN_WIDTH} до {max_width}, высота от {MIN_HEIGHT} до {max_height}.",
                parent=self.window,
            )
            return

        self.window.geometry(f"{width}x{height}")

    def reset_size(self):
        self.window.geometry(HOME_SIZE)


if __name__ == "__main__":
    window = tk.Tk()
    Puzzle(window)
    window.mainloop()
