import tkinter as tk

from input_validator import InputValidator
from settings_form import SettingsForm


class MenuScreen(tk.Frame):
    """Menu untuk mengisi nama pemain dan memilih pengaturan permainan."""

    MAX_NAME_LENGTH = 20

    def _init_(self, master, on_start, on_exit=None):
        super()._init_(master, padx=24, pady=20)

        self.on_start = on_start
        self.on_exit = on_exit

        # Register the validation function so Tkinter can call it on every
        # keystroke typed into the name fields.
        vcmd = (self.register(self._validate_name_length), "%P")

        tk.Label(
            self,
            text="MINESWEEPER VERSUS",
            font=("Arial", 20, "bold")
        ).pack(pady=(0, 14))

        name_frame = tk.LabelFrame(
            self,
            text="Nama Pemain",
            padx=12,
            pady=10
        )
        name_frame.pack(fill="x", pady=6)

        tk.Label(name_frame, text="Pemain 1:").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.player1_entry = tk.Entry(
            name_frame, width=24, validate="key", validatecommand=vcmd
        )
        self.player1_entry.grid(row=0, column=1, padx=8, pady=4)

        tk.Label(name_frame, text="Pemain 2:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.player2_entry = tk.Entry(
            name_frame, width=24, validate="key", validatecommand=vcmd
        )
        self.player2_entry.grid(row=1, column=1, padx=8, pady=4)

        tk.Label(
            name_frame,
            text=f"(maks {self.MAX_NAME_LENGTH} karakter)",
            font=("Arial", 8),
            fg="gray"
        ).grid(row=2, column=0, columnspan=2, sticky="w")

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

    def _start_game(self):
        try:
            player1 = InputValidator.player_name(
                self.player1_entry.get(), "Player 1"
            )
            player2 = InputValidator.player_name(
                self.player2_entry.get(), "Player 2"
            )
            settings = self.settings_form.get_settings()

        except ValueError as error:
            self.error_label.config(text=str(error))
            return

        self.error_label.config(text="")
        self.on_start(player1, player2, settings)