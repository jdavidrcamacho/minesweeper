# 🧨 Minesweeper

Kalimotxo's Minesweeper is a desktop game built with Python and Tkinter.

![Original Minesweeper artwork](assets/mine.png)

## Run the game

Use Python 3.8 or newer with Tkinter and a graphical desktop. Run `python -m tkinter` to check that Tkinter can open a window. Some Linux distributions ship Tkinter separately.

From the repository, run either launcher.

```bash
python mines.py
python src/mines.py
```

With Poetry, you can also run `poetry install` followed by `poetry run minesweeper`.

## Play

- Click a covered cell or focus it and press Space to reveal it. Your first reveal is always safe.
- Right-click or press F on a focused cell to toggle a flag. Flags protect cells from being opened, including during automatic reveals.
- Numbers show how many mines touch a cell. Empty cells automatically reveal neighboring safe cells.
- Reveal every safe cell to win. Selecting a mine ends the game and shows where the mines were.
- Select **New Game** to start a fresh board using the current settings. You can set 1–24 rows, 1–30 columns, and any mine count below the number of cells.

## Development

Use Python 3.10 or newer for development. Run `poetry install` to install the development tools into the project environment. Then run `make static-check` to check formatting, lint, types, and docstrings. Use `make format-fix` to apply formatting. The static checks and formatter use Poetry's environment automatically.

Run `make test` to check the game rules with your current Python interpreter.

2019–2026 — João Camacho
