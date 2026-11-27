"""
MINESWEEPER VERSUS  (1 vs 1, real-time, satu layar dibagi dua)
Proyek Akhir - Programming Techniques

Cara menjalankan:   python main.py
Hanya memakai library bawaan Python: tkinter, random, time.

KONTROL
  Player 1 : W A S D = gerak kursor | SPASI = buka kotak | F = pasang/lepas bendera
  Player 2 : Panah   = gerak kursor | . (titik) atau Enter = buka | / atau Shift kanan = bendera
  P = pause
ATURAN
  - Kedua papan identik (seed sama), jadi adil.
  - Pemain pertama yang membuka SEMUA kotak aman menang.
  - Kena ranjau  -> kursor beku beberapa detik, skor berkurang.
  - Membuka area besar sekaligus (>= ATTACK_THRESHOLD kotak) -> MENYERANG lawan:
    beberapa kotak lawan yang sudah terbuka ditutup lagi (seperti garbage di Tetris).
  - Waktu habis -> skor tertinggi menang.

STRUKTUR CLASS (Meeting 11)
  Cell  <- SafeCell, MineCell        (inheritance + polymorphism: on_reveal)
  Board                              (encapsulation: _grid, _revealed_count)
  Player <- HumanPlayer, BotPlayer   (inheritance + polymorphism: next_move, press)
  Game                               (logika permainan, tanpa tkinter)
  App                                (tampilan tkinter: menu, papan, hasil)
"""

import random
import time
import tkinter as tk

# ======================================================================
# KONSTANTA  (angka-angka pengaturan game dikumpulkan di satu tempat)
# ======================================================================
MIN_SIZE = 5            # ukuran papan minimum (baris/kolom)
MAX_SIZE = 20           # ukuran papan maksimum
DEFAULT_ROWS = 10
DEFAULT_COLS = 10
DEFAULT_MINES = 15

TIME_LIMIT = 300        # detik (5 menit)
FREEZE_SECONDS = 4.0    # lama beku setelah kena ranjau
ATTACK_THRESHOLD = 8    # buka >= 8 kotak sekaligus -> serang lawan
ATTACK_COVER = 3        # jumlah kotak lawan yang ditutup lagi
POINTS_PER_CELL = 10
MINE_PENALTY = 30
TICK_MS = 50            # game diperbarui tiap 50 ms (20x per detik)

# Warna (tema gelap)
BG = "#1b1f2a"
PANEL = "#252b3a"
TEXT = "#e8ecf4"
MUTED = "#8b93a7"
P1_COLOR = "#4aa3ff"
P2_COLOR = "#ff6b9d"
TILE_COVERED = "#3a4358"
TILE_REVEALED = "#12151d"
MINE_BG = "#7a1f2b"

# Dictionary: angka tetangga -> warna angka (Meeting 3)
NUMBER_COLORS = {
    1: "#4aa3ff", 2: "#3ecf6e", 3: "#ff6b6b", 4: "#b388ff",
    5: "#ff9f43", 6: "#2ed3c6", 7: "#e8e8e8", 8: "#9aa0a6",
}

# Dictionary: aksi -> tombol keyboard tiap pemain (Meeting 3)
P1_KEYS = {"up": "w", "down": "s", "left": "a", "right": "d",
           "reveal": "space", "flag": "f"}
# Player 2: tiap aksi boleh punya BEBERAPA tombol (tuple), supaya aman di semua keyboard.
#   buka    = titik (.)  atau  Enter
#   bendera = garis miring (/)  atau  Shift kanan
P2_KEYS = {"up": "up", "down": "down", "left": "left", "right": "right",
           "reveal": ("period", ".", "return", "kp_enter"),
           "flag": ("slash", "/", "shift_r", "kp_0")}

# Tampilkan tombol terakhir yang ditekan di bawah layar (untuk cek keyboard).
# Ubah ke False kalau tidak perlu.
SHOW_LAST_KEY = True


# ======================================================================
# FUNGSI BANTU  (Meeting 5: function, string, f-string)
# ======================================================================
def format_time(seconds):
    """Ubah detik menjadi teks MM:SS, contoh 125 -> '02:05'."""
    total = int(seconds)
    minutes = total // 60          # floor division (Meeting 2)
    secs = total % 60              # modulus (Meeting 2)
    return f"{minutes:02d}:{secs:02d}"


def parse_settings(rows_text, cols_text, mines_text):
    """
    Validasi input menu (Meeting 6: try/except).
    Mengembalikan (rows, cols, mines) berupa int,
    atau melempar ValueError dengan pesan yang ramah pengguna.
    """
    try:
        rows = int(rows_text.strip())
        cols = int(cols_text.strip())
        mines = int(mines_text.strip())
    except ValueError:
        raise ValueError("Baris, kolom, dan ranjau harus berupa angka bulat.") from None

    if not (MIN_SIZE <= rows <= MAX_SIZE):
        raise ValueError(f"Baris harus antara {MIN_SIZE} dan {MAX_SIZE}.")
    if not (MIN_SIZE <= cols <= MAX_SIZE):
        raise ValueError(f"Kolom harus antara {MIN_SIZE} dan {MAX_SIZE}.")

    max_mines = rows * cols - 9
    if not (1 <= mines <= max_mines):
        raise ValueError(f"Jumlah ranjau harus antara 1 dan {max_mines}.")
    return rows, cols, mines


# ======================================================================
# CELL  (parent)  ->  SafeCell, MineCell  (child)
# ======================================================================
class Cell:
    """Satu kotak di papan. Status disimpan private (_), diubah lewat method."""

    is_mine = False   # atribut class; di-override oleh MineCell

    def __init__(self, row, col):
        self.row = row                      # public: posisi tidak berubah
        self.col = col
        self._is_revealed = False           # private: hanya boleh lewat method
        self._is_flagged = False
        self._neighbor_count = 0

    # --- getter ---
    def is_revealed(self):
        return self._is_revealed

    def is_flagged(self):
        return self._is_flagged

    def get_neighbor_count(self):
        return self._neighbor_count

    # --- setter / aksi (boleh menolak perubahan yang tidak valid) ---
    def set_neighbor_count(self, count):
        self._neighbor_count = count

    def toggle_flag(self):
        if self._is_revealed:               # kotak terbuka tidak bisa diberi bendera
            return False
        self._is_flagged = not self._is_flagged
        return True

    def reveal(self):
        if self._is_revealed or self._is_flagged:
            return False
        self._is_revealed = True
        return True

    def hide(self):
        """Dipakai serangan lawan: kotak ditutup kembali."""
        self._is_revealed = False
        self._is_flagged = False

    def on_reveal(self):
        """Polymorphism: tiap child menjawab dengan caranya sendiri."""
        raise NotImplementedError("Child class harus mengisi on_reveal()")


class SafeCell(Cell):
    is_mine = False

    def on_reveal(self):
        return "safe"


class MineCell(Cell):
    is_mine = True

    def on_reveal(self):
        return "mine"


# ======================================================================
# BOARD  (Encapsulation: _grid dan _revealed_count private)
# ======================================================================
class Board:
    def __init__(self, rows, cols, mine_count, seed):
        self.rows = rows
        self.cols = cols
        self.mine_count = mine_count
        self._grid = []                 # list of list of Cell (Meeting 3)
        self._revealed_count = 0
        self._build(seed)

    def _build(self, seed):
        rng = random.Random(seed)       # seed sama -> susunan ranjau sama
        all_positions = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        mine_positions = rng.sample(all_positions, self.mine_count)

        for r in range(self.rows):
            row_cells = []
            for c in range(self.cols):
                if (r, c) in mine_positions:
                    row_cells.append(MineCell(r, c))
                else:
                    row_cells.append(SafeCell(r, c))
            self._grid.append(row_cells)

        # hitung angka tetangga tiap kotak aman
        for r in range(self.rows):
            for c in range(self.cols):
                count = 0
                for nr, nc in self.neighbors(r, c):
                    if self._grid[nr][nc].is_mine:
                        count += 1
                self._grid[r][c].set_neighbor_count(count)

    # --- query ---
    def in_bounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, r, c):
        """Daftar posisi (row, col) dari 8 tetangga yang ada di dalam papan."""
        result = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if self.in_bounds(nr, nc):
                    result.append((nr, nc))
        return result

    def get_cell(self, r, c):
        return self._grid[r][c]

    def get_revealed_count(self):
        return self._revealed_count

    def safe_cells_left(self):
        return self.rows * self.cols - self.mine_count - self._revealed_count

    def is_cleared(self):
        return self.safe_cells_left() == 0

    def count_flags(self):
        total = 0
        for row in self._grid:
            for cell in row:
                if cell.is_flagged():
                    total += 1
        return total

    def covered_cells(self):
        """Semua posisi yang masih tertutup dan tidak diberi bendera."""
        result = []
        for row in self._grid:
            for cell in row:
                if not cell.is_revealed() and not cell.is_flagged():
                    result.append((cell.row, cell.col))
        return result

    def safe_covered_cells(self):
        result = []
        for r, c in self.covered_cells():
            if not self._grid[r][c].is_mine:
                result.append((r, c))
        return result

    # --- aksi ---
    def reveal(self, r, c):
        """
        Buka satu kotak. Mengembalikan (status, jumlah_kotak_terbuka).
        status: "ignored" | "mine" | "safe"
        """
        cell = self._grid[r][c]
        if not cell.reveal():                    # sudah terbuka / berbendera
            return ("ignored", 0)
        if cell.on_reveal() == "mine":           # polymorphism
            return ("mine", 0)
        cell.hide()                              # dibuka ulang oleh flood-fill agar terhitung
        opened = self._flood_reveal(r, c)
        return ("safe", opened)

    def _flood_reveal(self, r, c):
        """
        REKURSI (Meeting 7): kotak kosong (angka 0) membuka semua tetangganya.
        Base case: di luar papan / sudah terbuka / berbendera / ranjau.
        """
        if not self.in_bounds(r, c):
            return 0
        cell = self._grid[r][c]
        if cell.is_revealed() or cell.is_flagged() or cell.is_mine:
            return 0

        cell.reveal()
        self._revealed_count += 1
        total = 1
        if cell.get_neighbor_count() == 0:       # recursive case
            for nr, nc in self.neighbors(r, c):
                total += self._flood_reveal(nr, nc)
        return total

    def cover_random_cells(self, amount, rng):
        """Serangan: tutup lagi beberapa kotak ber-angka yang sudah terbuka."""
        candidates = []
        for row in self._grid:
            for cell in row:
                if (cell.is_revealed() and not cell.is_mine
                        and cell.get_neighbor_count() > 0):
                    candidates.append(cell)
        how_many = min(amount, len(candidates))
        for cell in rng.sample(candidates, how_many):
            cell.hide()
            self._revealed_count -= 1
        return how_many


# ======================================================================
# PLAYER (parent) -> HumanPlayer, BotPlayer (child)
# ======================================================================
class Player:
    def __init__(self, name, board, color):
        self.name = name                    # public
        self.color = color                  # public
        self._board = board                 # private
        self._score = 0
        self._cursor = (0, 0)               # tuple (row, col)
        self._frozen_until = 0.0
        self._last_flag_time = -10.0

    def get_board(self):
        return self._board

    def get_score(self):
        return self._score

    def get_cursor(self):
        return self._cursor

    def add_score(self, amount):
        self._score = max(0, self._score + amount)    # skor tidak boleh negatif

    def set_cursor(self, r, c):
        if self._board.in_bounds(r, c):
            self._cursor = (r, c)

    def move_cursor(self, dr, dc):
        r, c = self._cursor
        self.set_cursor(r + dr, c + dc)

    def freeze(self, now, seconds):
        self._frozen_until = now + seconds

    def is_frozen(self, now):
        return now < self._frozen_until

    def frozen_left(self, now):
        return max(0.0, self._frozen_until - now)

    def can_flag(self, now):
        """Jeda 0.2 detik agar menahan tombol tidak membuat bendera berkedip."""
        if now - self._last_flag_time >= 0.2:
            self._last_flag_time = now
            return True
        return False

    # --- diisi child (polymorphism) ---
    def press(self, keysym, char=""):
        pass

    def next_move(self, now):
        return None

    def clear_pending(self):
        pass


class HumanPlayer(Player):
    def __init__(self, name, board, color, keys):
        super().__init__(name, board, color)
        # dictionary: tombol -> aksi (satu aksi boleh punya banyak tombol)
        actions = {
            "up": ("move", -1, 0),
            "down": ("move", 1, 0),
            "left": ("move", 0, -1),
            "right": ("move", 0, 1),
            "reveal": ("reveal",),
            "flag": ("flag",),
        }
        self._bindings = {}
        for name, action in actions.items():
            options = keys[name]
            if isinstance(options, str):         # satu tombol -> jadikan tuple
                options = (options,)
            for key in options:
                self._bindings[key.lower()] = action
        self._queue = []                    # antrean aksi dari keyboard

    def press(self, keysym, char=""):
        # cek nama tombol (keysym) dulu, lalu karakter yang diketik
        action = self._bindings.get(keysym)
        if action is None and char:
            action = self._bindings.get(char.lower())
        if action is not None and len(self._queue) < 5:
            self._queue.append(action)

    def next_move(self, now):
        if self._queue:
            return self._queue.pop(0)
        return None

    def clear_pending(self):
        self._queue = []


class BotPlayer(Player):
    """Bot sederhana: kadang 'mengintip' kotak aman, kadang menebak."""

    def __init__(self, name, board, color, accuracy=0.55, delay=1.0):
        super().__init__(name, board, color)
        self._accuracy = accuracy
        self._delay = delay
        self._next_time = 1.5
        self._rng = random.Random()

    def next_move(self, now):
        if now < self._next_time:
            return None
        self._next_time = now + self._delay + self._rng.random() * 0.8

        covered = self._board.covered_cells()
        if not covered:
            return None
        safe = self._board.safe_covered_cells()
        if safe and self._rng.random() < self._accuracy:
            r, c = self._rng.choice(safe)
        else:
            r, c = self._rng.choice(covered)
        return ("reveal_at", r, c)


# ======================================================================
# GAME  (logika permainan murni, tanpa tkinter -> mudah dites)
# ======================================================================
class Game:
    def __init__(self, rows, cols, mines, p2_is_bot=False):
        seed = random.randint(0, 10 ** 9)
        board1 = Board(rows, cols, mines, seed)
        board2 = Board(rows, cols, mines, seed)      # seed sama = papan sama

        player1 = HumanPlayer("Player 1", board1, P1_COLOR, P1_KEYS)
        if p2_is_bot:
            player2 = BotPlayer("Bot", board2, P2_COLOR)
        else:
            player2 = HumanPlayer("Player 2", board2, P2_COLOR, P2_KEYS)
        self.players = [player1, player2]            # list (Meeting 3)

        self.state = "playing"                       # "playing" / "finished"
        self.winner = None                           # Player atau None (seri)
        self.finish_reason = ""
        self._clock = 0.0                            # jam game (berhenti saat pause)
        self._rng = random.Random()
        self._message = "Mulai! Buka semua kotak aman lebih dulu."
        self._message_until = 4.0

    # --- info untuk tampilan ---
    def get_clock(self):
        return self._clock

    def get_time_left(self):
        return max(0.0, TIME_LIMIT - self._clock)

    def get_message(self):
        if self._clock < self._message_until:
            return self._message
        return ""

    def _set_message(self, text, duration=3.0):
        self._message = text
        self._message_until = self._clock + duration

    # --- input & loop ---
    def handle_key(self, keysym, char=""):
        for player in self.players:
            player.press(keysym, char)       # polymorphism: bot mengabaikan

    def tick(self, dt):
        """Dipanggil tiap TICK_MS. dt = detik sejak tick sebelumnya."""
        if self.state != "playing":
            return
        self._clock += dt

        for player in self.players:
            if player.is_frozen(self._clock):
                player.clear_pending()
                continue
            action = player.next_move(self._clock)
            if action is not None:
                self._apply_action(player, action)
            if self.state != "playing":
                return

        if self._clock >= TIME_LIMIT:
            self._finish_by_time()

    # --- aturan ---
    def _apply_action(self, player, action):
        kind = action[0]
        if kind == "move":
            player.move_cursor(action[1], action[2])
        elif kind == "flag":
            if player.can_flag(self._clock):
                r, c = player.get_cursor()
                player.get_board().get_cell(r, c).toggle_flag()
        elif kind == "reveal":
            r, c = player.get_cursor()
            self._reveal(player, r, c)
        elif kind == "reveal_at":
            player.set_cursor(action[1], action[2])
            self._reveal(player, action[1], action[2])

    def _opponent_of(self, player):
        if player is self.players[0]:
            return self.players[1]
        return self.players[0]

    def _reveal(self, player, r, c):
        status, opened = player.get_board().reveal(r, c)

        if status == "mine":
            player.freeze(self._clock, FREEZE_SECONDS)
            player.add_score(-MINE_PENALTY)
            self._set_message(f"{player.name} kena ranjau! Beku {int(FREEZE_SECONDS)} detik.")

        elif status == "safe":
            player.add_score(opened * POINTS_PER_CELL)
            if opened >= ATTACK_THRESHOLD:
                self._attack(player, self._opponent_of(player), opened)
            if player.get_board().is_cleared():
                self._finish(player, "membersihkan seluruh papan")

    def _attack(self, attacker, victim, opened):
        covered = victim.get_board().cover_random_cells(ATTACK_COVER, self._rng)
        if covered > 0:
            self._set_message(
                f"{attacker.name} membuka {opened} kotak sekaligus dan MENYERANG {victim.name}!")

    def _finish(self, winner, reason):
        self.state = "finished"
        self.winner = winner
        self.finish_reason = reason

    def _finish_by_time(self):
        p1, p2 = self.players
        if p1.get_score() > p2.get_score():
            self._finish(p1, "waktu habis, skor tertinggi")
        elif p2.get_score() > p1.get_score():
            self._finish(p2, "waktu habis, skor tertinggi")
        else:
            self._finish(None, "waktu habis, skor sama")


# ======================================================================
# APP  (tampilan tkinter: menu, papan permainan, layar hasil)
# ======================================================================
class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Minesweeper Versus")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.game = None
        self._screen = "menu"
        self._paused = False
        self._after_id = None
        self._last_tick = 0.0
        self._cell_size = 30
        self._settings = (DEFAULT_ROWS, DEFAULT_COLS, DEFAULT_MINES, False)

        self._canvases = []
        self._info_labels = []
        self._timer_label = None
        self._message_label = None
        self._pause_button = None
        self._bottom = None
        self._last_key_label = None

        self.root.bind("<KeyPress>", self._on_key)
        self.show_menu()

    def run(self):
        self.root.mainloop()

    # ------------------------------------------------------------------
    # utilitas tampilan
    # ------------------------------------------------------------------
    def _clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _stop_loop(self):
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
            self._after_id = None

    def _center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_reqwidth()
        height = self.root.winfo_reqheight()
        x = max(0, (self.root.winfo_screenwidth() - width) // 2)
        y = max(0, (self.root.winfo_screenheight() - height) // 3)
        self.root.geometry(f"+{x}+{y}")

    def _make_button(self, parent, text, command, color=PANEL, width=14):
        button = tk.Button(parent, text=text, command=command, width=width,
                           font=("Helvetica", 11, "bold"), fg=TEXT, bg=color,
                           activebackground=MUTED, activeforeground=TEXT,
                           relief="flat", bd=0, padx=8, pady=6, takefocus=0)
        return button

    # ------------------------------------------------------------------
    # MENU
    # ------------------------------------------------------------------
    def show_menu(self):
        self._stop_loop()
        self.game = None
        self._screen = "menu"
        self._clear_screen()

        frame = tk.Frame(self.root, bg=BG, padx=50, pady=28)
        frame.pack()

        tk.Label(frame, text="MINESWEEPER", font=("Helvetica", 34, "bold"),
                 fg=TEXT, bg=BG).pack()
        tk.Label(frame, text="V E R S U S", font=("Helvetica", 16, "bold"),
                 fg=P2_COLOR, bg=BG).pack(pady=(0, 18))

        settings = tk.Frame(frame, bg=PANEL, padx=24, pady=16)
        settings.pack(fill="x")

        rows, cols, mines, is_bot = self._settings
        self._rows_var = tk.StringVar(value=str(rows))
        self._cols_var = tk.StringVar(value=str(cols))
        self._mines_var = tk.StringVar(value=str(mines))
        self._mode_var = tk.StringVar(value="bot" if is_bot else "human")

        self._add_setting_row(settings, "Baris", self._rows_var, 0)
        self._add_setting_row(settings, "Kolom", self._cols_var, 1)
        self._add_setting_row(settings, "Ranjau", self._mines_var, 2)

        tk.Label(settings, text="Lawan", font=("Helvetica", 12), fg=TEXT,
                 bg=PANEL).grid(row=3, column=0, sticky="w", pady=(10, 0))
        mode_frame = tk.Frame(settings, bg=PANEL)
        mode_frame.grid(row=3, column=1, sticky="w", pady=(10, 0))
        for text, value in (("Player 2", "human"), ("Bot", "bot")):
            tk.Radiobutton(mode_frame, text=text, value=value, variable=self._mode_var,
                           font=("Helvetica", 11), fg=TEXT, bg=PANEL,
                           selectcolor=TILE_REVEALED, activebackground=PANEL,
                           activeforeground=TEXT, takefocus=0).pack(side="left", padx=4)

        self._error_label = tk.Label(frame, text="", font=("Helvetica", 11),
                                     fg="#ff6b6b", bg=BG, wraplength=380)
        self._error_label.pack(pady=(10, 0))

        self._make_button(frame, "MULAI GAME", self._on_start, color=P1_COLOR,
                          width=22).pack(pady=(8, 6))
        self._make_button(frame, "Keluar", self.root.destroy, width=22).pack()

        help_text = ("Player 1:  W A S D = gerak   SPASI = buka   F = bendera\n"
                     "Player 2:  Panah = gerak   . atau Enter = buka   / atau Shift kanan = bendera\n"
                     "P = pause")
        tk.Label(frame, text=help_text, font=("Helvetica", 10), fg=MUTED, bg=BG,
                 justify="left").pack(pady=(16, 0))

        self._center_window()

    def _add_setting_row(self, parent, label, variable, row):
        tk.Label(parent, text=label, font=("Helvetica", 12), fg=TEXT,
                 bg=PANEL).grid(row=row, column=0, sticky="w", pady=4)
        entry = tk.Entry(parent, textvariable=variable, width=8, justify="center",
                         font=("Helvetica", 12), bg=TILE_REVEALED, fg=TEXT,
                         insertbackground=TEXT, relief="flat")
        entry.grid(row=row, column=1, sticky="w", padx=(20, 0), pady=4, ipady=3)

    def _on_start(self):
        try:
            rows, cols, mines = parse_settings(
                self._rows_var.get(), self._cols_var.get(), self._mines_var.get())
        except ValueError as error:
            self._error_label.config(text=str(error))
        else:
            self.start_game(rows, cols, mines, self._mode_var.get() == "bot")

    # ------------------------------------------------------------------
    # PERMAINAN
    # ------------------------------------------------------------------
    def start_game(self, rows, cols, mines, p2_is_bot):
        self._stop_loop()
        self._settings = (rows, cols, mines, p2_is_bot)
        self.game = Game(rows, cols, mines, p2_is_bot)
        self._paused = False
        self._screen = "game"
        self._cell_size = max(16, min(34, 400 // max(rows, cols)))
        self._build_game_screen()
        self._last_tick = time.time()
        self._loop()

    def _build_game_screen(self):
        self._clear_screen()
        game = self.game
        rows, cols = game.players[0].get_board().rows, game.players[0].get_board().cols
        board_w = cols * self._cell_size
        board_h = rows * self._cell_size

        # --- header: timer + pesan ---
        top = tk.Frame(self.root, bg=BG, pady=8)
        top.pack(fill="x")
        self._timer_label = tk.Label(top, text="05:00", font=("Helvetica", 28, "bold"),
                                     fg=TEXT, bg=BG)
        self._timer_label.pack()
        self._message_label = tk.Label(top, text="", font=("Helvetica", 12, "bold"),
                                       fg="#ffd166", bg=BG, height=1)
        self._message_label.pack()

        # --- dua papan berdampingan ---
        boards = tk.Frame(self.root, bg=BG, padx=16)
        boards.pack()
        self._canvases = []
        self._info_labels = []
        for index, player in enumerate(game.players):
            if index == 1:
                tk.Frame(boards, bg=MUTED, width=4).pack(side="left", fill="y", padx=14)
            column = tk.Frame(boards, bg=BG)
            column.pack(side="left")
            tk.Label(column, text=player.name.upper(), font=("Helvetica", 15, "bold"),
                     fg=player.color, bg=BG).pack()
            info = tk.Label(column, text="", font=("Helvetica", 10), fg=TEXT, bg=BG)
            info.pack(pady=(0, 4))
            canvas = tk.Canvas(column, width=board_w, height=board_h, bg=TILE_REVEALED,
                               highlightthickness=3, highlightbackground=player.color)
            canvas.pack()
            self._canvases.append(canvas)
            self._info_labels.append(info)

        # --- bagian bawah: tombol / hasil ---
        self._bottom = tk.Frame(self.root, bg=BG, pady=10)
        self._bottom.pack(fill="x")
        self._build_controls_bar()

        self.root.focus_set()
        self._center_window()

    def _build_controls_bar(self):
        for widget in self._bottom.winfo_children():
            widget.destroy()
        row = tk.Frame(self._bottom, bg=BG)
        row.pack()
        self._pause_button = self._make_button(row, "Pause (P)", self._toggle_pause, width=12)
        self._pause_button.pack(side="left", padx=6)
        self._make_button(row, "Menu", self.show_menu, width=12).pack(side="left", padx=6)
        self._last_key_label = None
        if SHOW_LAST_KEY:
            self._last_key_label = tk.Label(self._bottom, text="Tombol terakhir: -",
                                            font=("Helvetica", 9), fg=MUTED, bg=BG)
            self._last_key_label.pack(pady=(6, 0))

    def _toggle_pause(self):
        if self.game is None or self.game.state != "playing":
            return
        self._paused = not self._paused
        if self._pause_button is not None:
            self._pause_button.config(text="Lanjut (P)" if self._paused else "Pause (P)")
        self.root.focus_set()

    def _on_key(self, event):
        key = event.keysym.lower()
        if self._screen == "game" and self._last_key_label is not None:
            self._last_key_label.config(text=f"Tombol terakhir: {event.keysym}")
        if self._screen == "menu":
            if key in ("return", "kp_enter"):
                self._on_start()
            return
        if self._screen != "game" or self.game is None:
            return
        if key == "p":
            self._toggle_pause()
            return
        if self._paused or self.game.state != "playing":
            return
        self.game.handle_key(key, event.char)

    def _loop(self):
        """Loop utama: update logika -> gambar ulang -> jadwalkan lagi."""
        if self.game is None:
            return
        now = time.time()
        dt = min(now - self._last_tick, 0.2)     # batasi supaya tidak 'loncat'
        self._last_tick = now

        if not self._paused:
            self.game.tick(dt)
        self._render()

        if self.game.state == "finished":
            self._after_id = None
            self._show_result()
            return
        self._after_id = self.root.after(TICK_MS, self._loop)

    # ------------------------------------------------------------------
    # MENGGAMBAR
    # ------------------------------------------------------------------
    def _render(self):
        game = self.game
        clock = game.get_clock()
        finished = game.state == "finished"

        time_left = game.get_time_left()
        self._timer_label.config(text=format_time(time_left),
                                 fg="#ff6b6b" if time_left < 30 else TEXT)
        self._message_label.config(text="PAUSE" if self._paused else game.get_message())

        for index, player in enumerate(game.players):
            board = player.get_board()
            flags_left = board.mine_count - board.count_flags()
            self._info_labels[index].config(
                text=f"Skor: {player.get_score()}     Bendera: {flags_left}"
                     f"     Sisa kotak aman: {board.safe_cells_left()}")
            self._draw_board(self._canvases[index], player, clock, finished)

    def _draw_board(self, canvas, player, clock, show_mines):
        canvas.delete("all")
        board = player.get_board()
        size = self._cell_size
        number_font = ("Helvetica", max(8, int(size * 0.5)), "bold")

        for r in range(board.rows):
            for c in range(board.cols):
                cell = board.get_cell(r, c)
                x1, y1 = c * size, r * size
                x2, y2 = x1 + size, y1 + size

                if cell.is_revealed():
                    if cell.is_mine:
                        canvas.create_rectangle(x1, y1, x2, y2, fill=MINE_BG, outline=BG)
                        self._draw_mine(canvas, x1, y1, size)
                    else:
                        canvas.create_rectangle(x1, y1, x2, y2, fill=TILE_REVEALED, outline=BG)
                        count = cell.get_neighbor_count()
                        if count > 0:
                            canvas.create_text(x1 + size / 2, y1 + size / 2, text=str(count),
                                               fill=NUMBER_COLORS[count], font=number_font)
                else:
                    canvas.create_rectangle(x1, y1, x2, y2, fill=TILE_COVERED, outline=BG)
                    if cell.is_flagged():
                        self._draw_flag(canvas, x1, y1, size)
                    elif show_mines and cell.is_mine:
                        self._draw_mine(canvas, x1, y1, size)

        # kursor pemain
        cr, cc = player.get_cursor()
        canvas.create_rectangle(cc * size + 1, cr * size + 1,
                                (cc + 1) * size - 1, (cr + 1) * size - 1,
                                outline=player.color, width=3)

        # overlay beku
        if player.is_frozen(clock):
            width = board.cols * size
            height = board.rows * size
            canvas.create_rectangle(0, 0, width, height, fill="#0b0e14", stipple="gray50",
                                    outline="")
            canvas.create_text(width / 2, height / 2,
                               text=f"BEKU  {player.frozen_left(clock):.1f}s",
                               fill="#9be7ff", font=("Helvetica", 22, "bold"))

    def _draw_mine(self, canvas, x1, y1, size):
        cx, cy, radius = x1 + size / 2, y1 + size / 2, size * 0.25
        canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                           fill="#0b0e14", outline="#dddddd")

    def _draw_flag(self, canvas, x1, y1, size):
        cx = x1 + size * 0.5
        canvas.create_line(cx, y1 + size * 0.2, cx, y1 + size * 0.8, fill="#dddddd", width=2)
        canvas.create_polygon(cx, y1 + size * 0.2, cx + size * 0.3, y1 + size * 0.35,
                              cx, y1 + size * 0.5, fill="#ff5252", outline="")

    # ------------------------------------------------------------------
    # HASIL
    # ------------------------------------------------------------------
    def _show_result(self):
        game = self.game
        for widget in self._bottom.winfo_children():
            widget.destroy()
        self._last_key_label = None

        if game.winner is None:
            title, color = "SERI!", TEXT
        else:
            title, color = f"{game.winner.name.upper()} MENANG!", game.winner.color

        tk.Label(self._bottom, text=title, font=("Helvetica", 24, "bold"),
                 fg=color, bg=BG).pack()
        tk.Label(self._bottom, text=f"({game.finish_reason})", font=("Helvetica", 11),
                 fg=MUTED, bg=BG).pack(pady=(0, 8))

        row = tk.Frame(self._bottom, bg=BG)
        row.pack()
        self._make_button(row, "Main Lagi", self._play_again, color=P1_COLOR,
                          width=14).pack(side="left", padx=6)
        self._make_button(row, "Menu Utama", self.show_menu, width=14).pack(side="left", padx=6)
        self._center_window()

    def _play_again(self):
        rows, cols, mines, is_bot = self._settings
        self.start_game(rows, cols, mines, is_bot)


# ======================================================================
if __name__ == "__main__":
    App().run()
