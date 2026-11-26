"""
person1_cells.py  -  Bagian 1: Cell dan tampilan papan (Minesweeper Versus)

Isi file ini (5 class):
    Cell          : class induk (parent), menyimpan state satu kotak
    SafeCell      : anak dari Cell, kotak aman
    MineCell      : anak dari Cell, kotak ranjau
    CellRenderer  : menggambar satu kotak
    BoardView     : menggambar seluruh papan + menerjemahkan klik mouse

Catatan:
    - Awalan "_" pada nama attribute = private (konvensi Python, sesuai materi
      Pertemuan 11: "please don't change me directly").
    - Untuk membaca/mengubah attribute private, pakai method (is_revealed(), dll).
"""

import tkinter as tk

wwwwwww
# ----------------------------------------------------------------------
# 1. Cell  (PARENT CLASS)
# ----------------------------------------------------------------------
class Cell:
    """Satu kotak di papan. Menyimpan posisi dan status kotak."""

    def __init__(self, row, col):
        # public: posisi tidak pernah berubah dan aman dibaca siapa saja
        self.row = row
        self.col = col
        # private: status hanya boleh diubah lewat method (encapsulation)
        self._revealed = False   # sudah dibuka?
        self._flagged = False    # sedang diberi bendera?
        self._adjacent = 0       # jumlah ranjau di 8 tetangga

    # ---- pertanyaan tentang status ----
    def is_mine(self):
        """Cell biasa dianggap bukan ranjau. MineCell akan menimpa ini."""
        return False

    def is_revealed(self):
        return self._revealed

    def is_flagged(self):
        return self._flagged

    def get_adjacent(self):
        return self._adjacent

    def set_adjacent(self, count):
        """Dipanggil Board setelah ranjau diletakkan."""
        self._adjacent = count

    # ---- aksi ----
    def reveal(self):
        """Buka kotak. True jika baru terbuka, False jika diabaikan
        (sudah terbuka atau sedang diberi bendera)."""
        if self._revealed or self._flagged:
            return False
        self._revealed = True
        return True

    def toggle_flag(self):
        """Pasang/lepas bendera. Kotak yang sudah terbuka tidak bisa diberi
        bendera. True jika berhasil, False jika diabaikan."""
        if self._revealed:
            return False
        self._flagged = not self._flagged
        return True

    def on_reveal(self):
        """Respon saat dibuka: "safe" atau "mine".
        Dibuat kosong di parent; wajib diisi oleh class anak (polymorphism)."""
        raise NotImplementedError("Class anak harus mengisi on_reveal()")


# ----------------------------------------------------------------------
# 2. SafeCell  (CHILD of Cell)
# ----------------------------------------------------------------------
class SafeCell(Cell):
    """Kotak aman."""

    def on_reveal(self):
        return "safe"


# ----------------------------------------------------------------------
# 3. MineCell  (CHILD of Cell)
# ----------------------------------------------------------------------
class MineCell(Cell):
    """Kotak ranjau."""

    def is_mine(self):
        return True

    def on_reveal(self):
        return "mine"


# ----------------------------------------------------------------------
# 4. CellRenderer
# ----------------------------------------------------------------------
class CellRenderer:
    """Menggambar SATU kotak di Canvas. Tidak tahu aturan game,
    hanya tahu cara menggambar."""

    NUMBER_COLORS = {
        1: "#1e66f5", 2: "#2e9e44", 3: "#d63031", 4: "#6c3fb5",
        5: "#a4161a", 6: "#0f8b8d", 7: "#222222", 8: "#6b7280",
    }
    COVERED = "#aeb8c6"
    COVERED_LIGHT = "#d5dce6"
    COVERED_DARK = "#7f8a9b"
    REVEALED = "#eef1f5"
    GRID = "#c3cad5"
    MINE_BG = "#ff6b6b"
    FLAG_RED = "#e03131"

    def draw(self, canvas, cell, x, y, size, show_mine=False):
        """Gambar `cell` dengan pojok kiri-atas di (x, y).
        show_mine=True membuka tampilan ranjau yang masih tertutup
        (dipakai saat game selesai)."""
        if cell.is_revealed():
            self._draw_revealed(canvas, cell, x, y, size)
        elif show_mine and cell.is_mine() and not cell.is_flagged():
            self._draw_revealed(canvas, cell, x, y, size, bg=self.REVEALED)
        else:
            self._draw_covered(canvas, cell, x, y, size)

    # ---- bagian-bagian gambar ----
    def _draw_covered(self, canvas, cell, x, y, size):
        b = max(2, size // 10)   # tebal efek timbul
        canvas.create_rectangle(x, y, x + size, y + size,
                                fill=self.COVERED, outline=self.GRID)
        canvas.create_polygon(x, y, x + size, y, x + size - b, y + b,
                              x + b, y + b, x + b, y + size - b, x, y + size,
                              fill=self.COVERED_LIGHT, outline="")
        canvas.create_polygon(x + size, y + size, x, y + size,
                              x + b, y + size - b, x + size - b, y + size - b,
                              x + size - b, y + b, x + size, y,
                              fill=self.COVERED_DARK, outline="")
        if cell.is_flagged():
            self._draw_flag(canvas, x, y, size)

    def _draw_revealed(self, canvas, cell, x, y, size, bg=None):
        if cell.is_mine():
            fill = self.MINE_BG if cell.is_revealed() else self.REVEALED
            canvas.create_rectangle(x, y, x + size, y + size,
                                    fill=fill, outline=self.GRID)
            self._draw_mine(canvas, x, y, size)
            return
        canvas.create_rectangle(x, y, x + size, y + size,
                                fill=bg or self.REVEALED, outline=self.GRID)
        n = cell.get_adjacent()
        if n > 0:
            canvas.create_text(x + size / 2, y + size / 2, text=str(n),
                               fill=self.NUMBER_COLORS.get(n, "#222222"),
                               font=("Helvetica", int(size * 0.5), "bold"))

    def _draw_flag(self, canvas, x, y, size):
        cx = x + size / 2
        canvas.create_line(cx, y + size * 0.2, cx, y + size * 0.8,
                           width=2, fill="#222222")
        canvas.create_polygon(cx, y + size * 0.2, cx + size * 0.28,
                              y + size * 0.35, cx, y + size * 0.5,
                              fill=self.FLAG_RED, outline="")
        canvas.create_line(cx - size * 0.2, y + size * 0.8,
                           cx + size * 0.2, y + size * 0.8,
                           width=2, fill="#222222")

    def _draw_mine(self, canvas, x, y, size):
        cx, cy = x + size / 2, y + size / 2
        r = size * 0.22
        for dx, dy in ((1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7)):
            canvas.create_line(cx - dx * r * 1.6, cy - dy * r * 1.6,
                               cx + dx * r * 1.6, cy + dy * r * 1.6,
                               width=2, fill="#222222")
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                           fill="#222222", outline="#222222")


# ----------------------------------------------------------------------
# 5. BoardView
# ----------------------------------------------------------------------
class BoardView:
    """Menggambar seluruh papan dan mengubah klik mouse menjadi
    on_click(row, col, is_flag).

    Syarat untuk `board` (milik Person 3):
        board.rows, board.cols, board.get_cell(row, col), board.in_bounds(row, col)
    """

    def __init__(self, parent, board, on_click=None, cell_size=34):
        self._board = board
        self._on_click = on_click
        self._cell_size = cell_size
        self._renderer = CellRenderer()
        self._show_mines = False
        self._enabled = True

        width = board.cols * cell_size
        height = board.rows * cell_size
        self.canvas = tk.Canvas(parent, width=width, height=height,
                                highlightthickness=0, bg="#eef1f5")

        # klik kiri = buka, klik kanan = bendera
        self.canvas.bind("<Button-1>", self._left_click)
        self.canvas.bind("<Button-3>", self._right_click)
        # di macOS klik kanan terbaca Button-2 / Control+klik
        self.canvas.bind("<Button-2>", self._right_click)
        self.canvas.bind("<Control-Button-1>", self._right_click)

        self.draw()

    # ---- dipakai App ----
    def widget(self):
        """Canvas-nya, supaya App bisa .pack() / .grid()."""
        return self.canvas

    def pack(self, **options):
        self.canvas.pack(**options)

    def set_click_callback(self, callback):
        self._on_click = callback

    def set_enabled(self, enabled):
        """False = klik diabaikan (misal saat game selesai)."""
        self._enabled = enabled

    def show_mines(self, show=True):
        """True = tampilkan semua ranjau (saat game selesai)."""
        self._show_mines = show
        self.draw()

    def draw(self):
        """Gambar ulang seluruh papan dari state Board terbaru."""
        self.canvas.delete("all")
        size = self._cell_size
        for row in range(self._board.rows):
            for col in range(self._board.cols):
                cell = self._board.get_cell(row, col)
                self._renderer.draw(self.canvas, cell, col * size, row * size,
                                    size, show_mine=self._show_mines)

    refresh = draw   # nama lain, supaya App bebas pilih draw() / refresh()

    # ---- klik mouse ----
    def pixel_to_cell(self, x, y):
        """Koordinat pixel -> (row, col). None jika di luar papan."""
        col = int(x // self._cell_size)
        row = int(y // self._cell_size)
        if self._board.in_bounds(row, col):
            return row, col
        return None

    def _left_click(self, event):
        self._handle(event, False)

    def _right_click(self, event):
        self._handle(event, True)

    def _handle(self, event, is_flag):
        if not self._enabled or self._on_click is None:
            return
        position = self.pixel_to_cell(event.x, event.y)
        if position is None:
            return
        row, col = position
        self._on_click(row, col, is_flag)
