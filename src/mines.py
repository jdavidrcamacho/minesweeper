"""Kalimotxo's Minesweeper, a desktop game built with Tkinter."""

import random
import tkinter as tk
from functools import partial
from itertools import product
from tkinter import messagebox, ttk
from typing import Dict, Iterator, Optional, Set, Tuple

Cell = Tuple[int, int]
NUMBER_COLORS = (
    "#20242a",
    "#1649a5",
    "#176238",
    "#a12525",
    "#58289b",
    "#8a3919",
    "#00636b",
    "#343434",
    "#545454",
)


class Board:
    """Track one game independently of the interface."""

    def __init__(self, rows: int, columns: int, mine_count: int) -> None:
        if not (1 <= rows <= 24 and 1 <= columns <= 30):
            raise ValueError("Enter 1–24 rows and 1–30 columns.")
        if not (0 <= mine_count < rows * columns):
            raise ValueError(
                "Enter a nonnegative mine count below the number of cells."
            )
        self.rows = rows
        self.columns = columns
        self.mine_count = mine_count
        self.mines: Optional[Set[Cell]] = None
        self.flags: Set[Cell] = set()
        self.revealed: Dict[Cell, int] = {}
        self.hit: Optional[Cell] = None

    @property
    def won(self) -> bool:
        """Return whether every safe cell has been revealed."""
        return len(self.revealed) == self.rows * self.columns - self.mine_count

    def cells(self) -> Iterator[Cell]:
        """Yield every board position in row order."""
        return product(range(self.rows), range(self.columns))

    def neighbors(self, cell: Cell) -> Iterator[Cell]:
        """Yield adjacent positions inside the board."""
        row, column = cell
        for neighbor in product(
            range(max(0, row - 1), min(self.rows, row + 2)),
            range(max(0, column - 1), min(self.columns, column + 2)),
        ):
            if neighbor != cell:
                yield neighbor

    def toggle_flag(self, cell: Cell) -> None:
        """Mark or unmark a covered cell while play is active."""
        if self.won or self.hit is not None or cell in self.revealed:
            return
        if cell in self.flags:
            self.flags.remove(cell)
        else:
            self.flags.add(cell)

    def reveal(self, cell: Cell) -> None:
        """Open a cell, expanding through connected empty cells."""
        if self.won or self.hit is not None or cell in self.flags:
            return
        if self.mines is None:
            candidates = [position for position in self.cells() if position != cell]
            self.mines = set(random.sample(candidates, self.mine_count))
        mines = self.mines
        if cell in mines:
            self.hit = cell
            return
        pending = [cell]
        while pending:
            current = pending.pop()
            if current in self.revealed or current in self.flags:
                continue
            neighbors = list(self.neighbors(current))
            count = sum(neighbor in mines for neighbor in neighbors)
            self.revealed[current] = count
            if count == 0:
                pending.extend(neighbors)


class Minesweeper:
    """Present the board and controls in a single Tk window."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Kalimotxo's Minesweeper")
        root.minsize(360, 250)
        root.geometry(
            f"{min(740, root.winfo_screenwidth())}x"
            f"{min(570, root.winfo_screenheight() - 50)}"
        )

        controls = ttk.Frame(root, padding=10)
        controls.pack(fill="x")
        self.settings = []
        for column, (label, default) in enumerate(
            (("Rows", "9"), ("Columns", "9"), ("Mines", "10"))
        ):
            ttk.Label(controls, text=label).grid(row=0, column=column, sticky="w")
            entry = ttk.Entry(controls, width=6)
            entry.insert(0, default)
            entry.grid(row=1, column=column, padx=(0, 8), sticky="w")
            entry.bind("<Return>", lambda event: self.start())
            self.settings.append(entry)
        ttk.Button(controls, text="New Game", command=self.start).grid(row=1, column=3)

        self.status = tk.StringVar(master=root)
        ttk.Label(root, textvariable=self.status, padding=(10, 0, 10, 5)).pack(
            anchor="w"
        )
        ttk.Label(
            root,
            text="Click or Space to reveal. Right-click or F to flag.",
            padding=(10, 0, 10, 8),
        ).pack(anchor="w")

        viewport = ttk.Frame(root, padding=(10, 0, 10, 10))
        viewport.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(viewport, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        viewport.rowconfigure(0, weight=1)
        viewport.columnconfigure(0, weight=1)
        horizontal = ttk.Scrollbar(
            viewport, orient="horizontal", command=self.canvas.xview
        )
        vertical = ttk.Scrollbar(viewport, orient="vertical", command=self.canvas.yview)
        horizontal.grid(row=1, column=0, sticky="ew")
        vertical.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(
            xscrollcommand=horizontal.set, yscrollcommand=vertical.set
        )
        self.grid = ttk.Frame(self.canvas)
        self.canvas.create_window(0, 0, window=self.grid, anchor="nw")
        self.grid.bind("<Configure>", self.resize_board)
        self.buttons: Dict[Cell, tk.Button] = {}
        self.board: Board
        self.start()

    def resize_board(self, event: tk.Event) -> None:
        """Keep the scrollable area aligned to the board size."""
        self.canvas.configure(scrollregion=(0, 0, event.width, event.height))

    def start(self) -> None:
        """Validate settings, then replace the current board."""
        try:
            rows, columns, mines = (int(entry.get()) for entry in self.settings)
        except ValueError:
            messagebox.showerror(
                "Invalid board", "Enter whole numbers.", parent=self.root
            )
            return
        try:
            board = Board(rows, columns, mines)
        except ValueError as error:
            messagebox.showerror("Invalid board", str(error), parent=self.root)
            return

        self.board = board
        for button in self.buttons.values():
            button.destroy()
        self.buttons.clear()
        mac = self.root.tk.call("tk", "windowingsystem") == "aqua"
        for cell in board.cells():
            button = tk.Button(
                self.grid,
                width=3,
                height=1,
                relief="raised",
                command=partial(self.reveal, cell),
            )
            button.grid(row=cell[0], column=cell[1], sticky="nsew")
            button.bind("<Button-3>", partial(self.flag, cell))
            button.bind("<KeyPress-f>", partial(self.flag, cell))
            if mac:
                button.bind("<Button-2>", partial(self.flag, cell))
                button.bind("<Control-Button-1>", partial(self.flag, cell))
            self.buttons[cell] = button
        self.hidden_background = self.buttons[0, 0].cget("background")
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
        self.buttons[0, 0].focus_set()
        self.render()

    def reveal(self, cell: Cell) -> None:
        """Reveal a position and update the window."""
        self.board.reveal(cell)
        self.render()

    def flag(self, cell: Cell, event: tk.Event) -> str:
        """Toggle a flag and consume the input event."""
        self.board.toggle_flag(cell)
        self.render()
        return "break"

    def render(self) -> None:
        """Update cells and report the current game status."""
        board = self.board
        ended = board.won or board.hit is not None
        for cell, button in self.buttons.items():
            value = board.revealed.get(cell)
            options = {
                "text": "F" if cell in board.flags else "",
                "relief": "raised",
                "background": self.hidden_background,
                "disabledforeground": "#20242a",
            }
            if value is not None:
                options.update(
                    text=str(value) if value else "",
                    relief="sunken",
                    background="#e8ecf1",
                    disabledforeground=NUMBER_COLORS[value],
                )
            elif board.hit is not None and board.mines and cell in board.mines:
                options.update(
                    text="*", background="#f7adad" if cell == board.hit else "#d7dce4"
                )
            button.configure(
                **options, state="disabled" if ended or value is not None else "normal"
            )
        if board.won:
            self.status.set("You won! Select New Game to play again.")
        elif board.hit is not None:
            self.status.set("You hit a mine. Select New Game to try again.")
        else:
            self.status.set(f"Flags placed: {len(board.flags)} / {board.mine_count}")


def main() -> None:
    """Start the desktop game."""
    root = tk.Tk()
    Minesweeper(root)
    root.mainloop()


if __name__ == "__main__":
    main()
