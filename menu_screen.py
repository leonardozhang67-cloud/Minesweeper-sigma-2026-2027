import tkinter as tk

from input_validator import InputValidator
from settings_form import SettingsForm


class MenuScreen(tk.Frame):
    """Menu untuk mengisi nama pemain dan memilih pengaturan permainan."""

    MAX_NAME_LENGTH = 20
    MIN_PLAYERS = 2
    MAX_PLAYERS = 5

    def __init__(self, master, on_start, on_exit=None):
        super().__init__(master, padx=24, pady=20)

        self.on_start = on_start
        self.on_exit = on_exit
        self.player_entries = []

        # Register the validation function so Tkinter can call it on every
        # keystroke typed into the name fields.
        vcmd = (self.register(self._validate_name_length), "%P")

        tk.Label(
            self,
            text="MINESWEEPER VERSUS",
            font=("Arial", 20, "bold")
        ).pack(pady=(0, 14))

        count_frame = tk.Frame(self)
        count_frame.pack(fill = "x", pady = (0,6))
        tk.Label(count_frame, text = "Jumlah Pemain: ").pack(side="left")
        self.player_count_var = tk.IntVar(value = self.MIN_PLAYERS)
        self.player_count_spin = tk.Spinbox(
            count_frame,
            from_=self.MIN_PLAYERS,
            to=self.MAX_PLAYERS,
            width=4,
            textvariable=self.player_count_var,
            command=self._rebuild_name_entries,
        )
        self.player_count_spin.pack(side = "left", padx = 8)

        self.name_frame = tk.LabelFrame(
            self,
            text="Nama Pemain",
            padx=12,
            pady=10
        )
        self.name_frame.pack(fill="x", pady=6)

        self._vcmd = vcmd
        self._rebuild_name_entries()

        self.settings_form = SettingsForm(self)
        self.settings_form.pack(fill="x", pady=8)

        self.error_label = tk.Label(self, text="", fg="red")
        self.error_label.pack()

        tk.Button(
            self,
            text="Mulai Game",
            width=20,
            command=self._start_game
        ).pack(pady=6)

        if on_exit is not None:
            tk.Button(
                self,
                text="Keluar",
                width=20,
                command=on_exit
            ).pack()

    def _validate_name_length(self, proposed_text):
        """Reject keystrokes that would push the name past the limit."""
        return len(proposed_text) <= self.MAX_NAME_LENGTH

    def _rebuild_name_entries(self):
        try:
            count = int(self.player_count_var.get())
        except (ValueError, tk.TclError):
            count = self.MIN_PLAYERS
        count = max(self.MIN_PLAYERS, min(self.MAX_PLAYERS, count))
        self.player_count_var.set(count)

        for widget in self.name_frame.winfo_children():
            widget.destroy()
        self.player_entries = []

        for i in range(count):
            tk.Label(self.name_frame, text=f"Pemain {i + 1}:").grid(
                row=i, column=0, sticky="w", pady=4
            )
            entry = tk.Entry(
                self.name_frame, width=24, validate="key",
                validatecommand=self._vcmd
            )
            entry.grid(row=i, column=1, padx=8, pady=4)
            self.player_entries.append(entry)

        tk.Label(
            self.name_frame,
            text=f"(maks {self.MAX_NAME_LENGTH} karakter)",
            font=("Arial", 8),
            fg="gray"
        ).grid(row=count, column=0, columnspan=2, sticky="w")

    def _start_game(self):
        try:
            players = [
                InputValidator.player_name(entry.get(), f"Player {i + 1}")
                for i, entry in enumerate(self.player_entries)
            ]
            settings = self.settings_form.get_settings()

        except ValueError as error:
            self.error_label.config(text=str(error))
            return

        self.error_label.config(text="")
        self.on_start(players, settings)
