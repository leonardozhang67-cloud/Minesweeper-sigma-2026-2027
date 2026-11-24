
import tkinter as tk

class Cell:
    """Base cell. Holds state shared by safe and mine cells."""

    is_mine = False

    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.revealed = False
        self.flagged = False
        self.adjacent_mines = 0  

    def reveal(self):
        """Reveal this cell. Return True if newly revealed, else False.

        Flagged or already revealed cells are not revealed.
        """
        if self.revealed or self.flagged:
            return False
        self.revealed = True
        return True

    def toggle_flag(self):
        """Toggle the flag unless the cell is already revealed."""
        if self.revealed:
            return
        self.flagged = not self.flagged

    def on_reveal(self):
        """Return "safe" or "mine". Overridden by subclasses."""
        raise NotImplementedError


class SafeCell(Cell):
    is_mine = False

    def on_reveal(self):
        return "safe"


class MineCell(Cell):
    is_mine = True

    def on_reveal(self):
        return "mine"


class CellRenderer:
    """Draws one cell onto a tk.Canvas."""

    COVERED_BG = "#b0b8c4"
    COVERED_LIGHT = "#d8dde4"
    COVERED_DARK = "#7d8794"
    REVEALED_BG = "#eceff3"
    MINE_BG = "#e57373"
    GRID = "#9aa3ae"
    FLAG_COLOR = "#d32f2f"
    POLE_COLOR = "#333333"
    MINE_COLOR = "#222222"
    NUMBER_COLORS = {
        1: "#1976d2",
        2: "#388e3c",
        3: "#d32f2f",
        4: "#512da8",
        5: "#8d2f23",
        6: "#00838f",
        7: "#000000",
        8: "#616161",
    }

    def draw(self, canvas, cell, x, y, size):
        """Draw `cell` with its top-left corner at pixel (x, y)."""
        x2, y2 = x + size, y + size

        if not cell.revealed:
            self._draw_covered(canvas, x, y, x2, y2)
            if cell.flagged:
                self._draw_flag(canvas, x, y, size)
            return

        if cell.is_mine:
            canvas.create_rectangle(
                x, y, x2, y2, fill=self.MINE_BG, outline=self.GRID
            )
            self._draw_mine(canvas, x, y, size)
        else:
            canvas.create_rectangle(
                x, y, x2, y2, fill=self.REVEALED_BG, outline=self.GRID
            )
            if cell.adjacent_mines > 0:
                color = self.NUMBER_COLORS.get(cell.adjacent_mines, "#000000")
                canvas.create_text(
                    x + size / 2,
                    y + size / 2,
                    text=str(cell.adjacent_mines),
                    fill=color,
                    font=("Helvetica", max(8, int(size * 0.5)), "bold"),
                )
def _draw_covered(self, canvas, x, y, x2, y2):
        b = 3  # bevel thickness
        canvas.create_rectangle(x, y, x2, y2, fill=self.COVERED_BG,
                                outline=self.GRID)
        canvas.create_polygon(x, y, x2, y, x2 - b, y + b, x + b, y + b,
                              x + b, y2 - b, x, y2,
                              fill=self.COVERED_LIGHT, outline="")
        canvas.create_polygon(x2, y2, x, y2, x + b, y2 - b, x2 - b, y2 - b,
                              x2 - b, y + b, x2, y,
                              fill=self.COVERED_DARK, outline="")

def _draw_flag(self, canvas, x, y, size):
        px = x + size * 0.45
        canvas.create_line(px, y + size * 0.2, px, y + size * 0.8,
                           fill=self.POLE_COLOR, width=2)
        canvas.create_polygon(
            px, y + size * 0.2,
            px + size * 0.3, y + size * 0.35,
            px, y + size * 0.5,
            fill=self.FLAG_COLOR, outline="",
        )
        canvas.create_line(x + size * 0.25, y + size * 0.8,
                           x + size * 0.7, y + size * 0.8,
                           fill=self.POLE_COLOR, width=2)
        
def _draw_mine(self, canvas, x, y, size):
        cx, cy = x + size / 2, y + size / 2
        r = size * 0.22
        spike = size * 0.34
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            canvas.create_line(cx - dx * spike, cy - dy * spike,
                               cx + dx * spike, cy + dy * spike,
                               fill=self.MINE_COLOR, width=2)
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                           fill=self.MINE_COLOR, outline="")

class BoardView(tk.Frame):
    """Canvas-based board display.

    on_click is called as on_click(row, col, is_flag):
        left click  -> is_flag False
        right click -> is_flag True
    """

    def __init__(self, parent, board, on_click, cell_size=30):
        super().__init__(parent)
        self.board = board
        self.on_click = on_click
        self.cell_size = cell_size
        self.renderer = CellRenderer()
        self.enabled = True

        self.canvas = tk.Canvas(self, highlightthickness=0, bg="#8a929c")
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self._on_left_click)
        # Right click: Button-3 on Windows/Linux, Button-2 on macOS.
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<Button-2>", self._on_right_click)
        self.canvas.bind("<Control-Button-1>", self._on_right_click)

        self.set_board(board)

    def set_board(self, board):
        """Attach a (new) board, resize the canvas and redraw."""
        self.board = board
        self.canvas.config(
            width=board.cols * self.cell_size,
            height=board.rows * self.cell_size,
        )
        self.draw_board()

    def draw_board(self):
        """Redraw every cell."""
        self.canvas.delete("all")
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                cell = self.board.get_cell(r, c)
                self.renderer.draw(
                    self.canvas, cell,
                    c * self.cell_size, r * self.cell_size, self.cell_size,
                )

    def refresh(self):
        """Alias for draw_board(), for callers that prefer this name."""
        self.draw_board()

    def set_enabled(self, enabled):
        """Enable or disable mouse input (e.g. between turns)."""
        self.enabled = enabled

    def cell_at(self, x, y):
        """Convert canvas pixel (x, y) to (row, col), or None if outside."""
        if x < 0 or y < 0:
            return None
        row = int(y // self.cell_size)
        col = int(x // self.cell_size)
        if 0 <= row < self.board.rows and 0 <= col < self.board.cols:
            return row, col
        return None

    def _on_left_click(self, event):
        self._dispatch(event, is_flag=False)

    def _on_right_click(self, event):
        self._dispatch(event, is_flag=True)

    def _dispatch(self, event, is_flag):
        if not self.enabled:
            return
        pos = self.cell_at(event.x, event.y)
        if pos is None:
            return
        self.on_click(pos[0], pos[1], is_flag)