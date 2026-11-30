import random
import tkinter as tk

from cell import Cell


class Board(tk.Frame):
    """Build one shared board and enforce first-reveal and clear rules."""

    def __init__(self, master, settings, on_reveal):
        super().__init__(master, padx=8, pady=8)
        self.settings = settings
        self.on_reveal_callback = on_reveal
        self.first_reveal_done = False
        self.cells = []

        # Cell currently stores a flat list for neighbor lookup. Reset it for
        # this new board so games started from the menu do not mix cells.
        Cell.all = []
        Cell.before_reveal_callback = self._before_reveal
        Cell.on_reveal_callback = self._on_reveal

        for row in range(settings.rows):
            cell_row = []
            for col in range(settings.cols):
                cell = Cell(col, row)
                cell.create_btn_object(self)
                cell.cell_btn_object.grid(row=row, column=col, padx=1, pady=1)
                cell_row.append(cell)
            self.cells.append(cell_row)

        Cell.randommine(settings.mines)

    def _before_reveal(self, cell):
        """Move a mine away from the game's first clicked cell, if needed."""
        if self.first_reveal_done:
            return
        self.first_reveal_done = True
        if not cell.is_mine:
            return

        cell.is_mine = False
        candidates = [
            other for other in Cell.all
            if (other is not cell and not other.is_mine
                and not other.isopened and not other.is_mine_candidate)
        ]
        if not candidates:
            candidates = [
                other for other in Cell.all
                if other is not cell and not other.is_mine and not other.isopened
            ]
        if not candidates:
            # Valid settings always leave safe cells, but keep the rule safe
            # even if someone constructs a board with unusual settings.
            cell.is_mine = True
            raise ValueError("Cannot make the first reveal safe on this board.")
        random.choice(candidates).is_mine = True

    def _on_reveal(self, result, cell):
        if self.on_reveal_callback:
            self.on_reveal_callback(result, cell)

    @property
    def is_cleared(self):
        return all(
            cell.isopened for cell in Cell.all if not cell.is_mine
        )

    @property
    def revealed_safe_count(self):
        return sum(cell.isopened and not cell.is_mine for cell in Cell.all)
