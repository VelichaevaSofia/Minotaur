# main_gui.py
import tkinter as tk
from tkinter import ttk, messagebox
from model import Maze, FlowNetwork
from algorithm import push_relabel_max_flow

class MinotaurMazeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Лабиринт Минотавра")
        self.root.geometry("900x650")

        self.canvas = None
        self.cells = {}  # {(строка, столбец): (прямоугольник, текст)}
        self.grid_size = (5, 5)
        self.maze_grid = None    # двумерный массив: '.' — свободно, '#' — стена, 'M' — Минотавр
        self.minotaur_pos = None # позиция Минотавра
        self.cell_size = 40      # размер клетки

        self.draw_mode = 'free'

        self.create_widgets()

    def create_widgets(self):
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10, fill=tk.X)

        # размеры поля
        ttk.Label(control_frame, text="Размеры поля (N × M):").grid(row=0, column=0, padx=5)
        self.n_entry = ttk.Entry(control_frame, width=5)
        self.n_entry.insert(0, "5")
        self.n_entry.grid(row=0, column=1, padx=5)
        ttk.Label(control_frame, text="×").grid(row=0, column=2, padx=5)
        self.m_entry = ttk.Entry(control_frame, width=5)
        self.m_entry.insert(0, "5")
        self.m_entry.grid(row=0, column=3, padx=5)

        # рисуем
        ttk.Button(control_frame, text="Стена (#)", command=lambda: self.set_draw_mode('wall')).grid(row=0, column=4, padx=5)
        ttk.Button(control_frame, text="Минотавр (M)", command=lambda: self.set_draw_mode('minotaur')).grid(row=0, column=5, padx=5)
        ttk.Button(control_frame, text="Свободно (.)", command=lambda: self.set_draw_mode('free')).grid(row=0, column=6, padx=5)

        # действия
        ttk.Button(control_frame, text="Создать лабиринт", command=self.create_maze_canvas).grid(row=0, column=7, padx=10)
        ttk.Button(control_frame, text="Найти решение", command=self.solve_and_show_result).grid(row=0, column=8, padx=10)

        # текущий режим рисования
        self.mode_label = ttk.Label(control_frame, text="Режим: Свободно", foreground='blue')
        self.mode_label.grid(row=0, column=9, padx=10)
        # холст
        self.canvas_frame = ttk.Frame(self.root)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # строка внизу
        self.status_label = ttk.Label(self.root, text="Готово. Нажмите «Создать лабиринт»")
        self.status_label.pack(side=tk.BOTTOM, pady=5)

    def set_draw_mode(self, mode):
        self.draw_mode = mode
        # цвета каждого режима
        colors = {'wall': 'black', 'minotaur': 'red', 'free': 'black'}
        texts = {'wall': 'Стена (#)', 'minotaur': 'Минотавр (M)', 'free': 'Свободно (.)'}
        self.mode_label.config(text=f"Режим: {texts[mode]}", foreground=colors[mode])

    def create_maze_canvas(self):
        # создает холст
        try:
            n = int(self.n_entry.get())
            m = int(self.m_entry.get())
            if n <= 0 or m <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Введите положительные целые числа для N и M")
            return

        # инициализацируем пустой лабиринт
        self.grid_size = (n, m)
        self.maze_grid = [['.' for _ in range(m)] for _ in range(n)]
        self.minotaur_pos = None

        # очищаем старый холст
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()

        # создаем новый холст
        canvas_width = m * self.cell_size + 20
        canvas_height = n * self.cell_size + 20
        self.canvas = tk.Canvas(self.canvas_frame, width=canvas_width, height=canvas_height, bg='white')
        self.canvas.pack()

        # рисуем клетки
        self.cells = {}
        for i in range(n):
            for j in range(m):
                x1 = j * self.cell_size + 10
                y1 = i * self.cell_size + 10
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill='white', outline='black', tags=f"cell_{i}_{j}")
                text = self.canvas.create_text(x1 + self.cell_size//2, y1 + self.cell_size//2, text='.', font=("Arial", 12), tags=f"text_{i}_{j}")
                self.cells[(i, j)] = (rect, text)

                self.canvas.tag_bind(rect, '<Button-1>', lambda e, r=i, c=j: self.paint_cell(r, c))
                self.canvas.tag_bind(text, '<Button-1>', lambda e, r=i, c=j: self.paint_cell(r, c))

        self.status_label.config(text=f"Лабиринт {n}×{m} создан. Выберите режим и нажмите на клетки")

    def paint_cell(self, row, col):
        if self.draw_mode == 'wall':
            new_state = '#'
            color = 'black'
        elif self.draw_mode == 'minotaur':
            new_state = 'M'
            color = 'red'
        else:
            new_state = '.'
            color = 'white'

        # управление позицией Минотавра (должен быть только один)
        if new_state == 'M':
            if self.minotaur_pos is not None:
                old_r, old_c = self.minotaur_pos
                if (old_r, old_c) != (row, col):
                    # удаляем старого Минотавра
                    self.maze_grid[old_r][old_c] = '.'
                    old_rect, old_text = self.cells[(old_r, old_c)]
                    self.canvas.itemconfig(old_text, text='.')
                    self.canvas.itemconfig(old_rect, fill='white')
            self.minotaur_pos = (row, col)
        elif self.minotaur_pos == (row, col):
            self.minotaur_pos = None

        # обновляем
        self.maze_grid[row][col] = new_state
        rect, text_id = self.cells[(row, col)]
        self.canvas.itemconfig(text_id, text=new_state)
        self.canvas.itemconfig(rect, fill=color)

        self.status_label.config(text=f"Клетка ({row}, {col}) изменена на «{new_state}».")

    def solve_and_show_result(self):
        if self.maze_grid is None:
            messagebox.showwarning("Предупреждение", "Сначала создайте лабиринт!")
            return

        if self.minotaur_pos is None:
            messagebox.showwarning("Предупреждение", "Поставьте Минотавра («M») на одну из клеток!")
            return

        # минотавр не должен стоять на границе!!!!!
        r, c = self.minotaur_pos
        if r == 0 or r == self.grid_size[0] - 1 or c == 0 or c == self.grid_size[1] - 1:
            messagebox.showwarning("Предупреждение", "Минотавр стоит на границе! Он уже может выбраться. Задача не нужна")
            return

        try:
            # создаем модель и сеть
            maze = Maze(self.maze_grid, self.minotaur_pos)
            network = FlowNetwork(maze)
            result = push_relabel_max_flow(network)

            if result == 0:
                messagebox.showinfo("Результат", "Минотавр уже не может выбраться за пределы поля!\n\nНужно закрасить: 0 клеток")
                self.status_label.config(text="Минотавр изолирован. Решение: 0 клеток")
            elif result == float('inf'):
                messagebox.showinfo("Результат", "Ошибка: Минотавр не может быть соединён со стоком. Проверьте лабиринт")
                self.status_label.config(text="Ошибка в построении сети")
            else:
                messagebox.showinfo("Результат", f"Минимальное количество клеток, которые нужно закрасить:\n\n{result}")
                self.status_label.config(text=f"Решено! Минимальное количество клеток: {result}")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка при решении:\n{e}")
            self.status_label.config(text=f"Ошибка: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MinotaurMazeApp(root)
    root.mainloop()