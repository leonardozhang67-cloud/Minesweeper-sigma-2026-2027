import tkinter as tk

from difficulty import Difficulty
from input_validator import InputValidator


class SettingsForm(tk.LabelFrame):
    """Tampilan untuk memilih tingkat kesulitan dan ukuran papan."""

    def __init__(self, master):
        super().__init__(
            master,
            text="Pengaturan Permainan",
            padx=12,
            pady=10
        )

        self.selected_difficulty = "easy"

        tk.Label(self, text="Pilih tingkat kesulitan:").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=4
        )

        # Tombol preset dibuat menggunakan Button yang dipelajari di Tkinter.
        self.difficulty_buttons = {}

        for column, option in enumerate(Difficulty.options()):
            key, label, settings = option

            button = tk.Button(
                self,
                text=label,
                width=10,
                command=lambda selected=key: self.select_difficulty(selected)
            )
            button.grid(row=1, column=column, padx=3, pady=5)
            self.difficulty_buttons[key] = button

        self.info_label = tk.Label(self, text="")
        self.info_label.grid(
            row=2, column=0, columnspan=4, sticky="w", pady=4
        )

        self.custom_frame = tk.Frame(self)
        self.custom_frame.grid(
            row=3, column=0, columnspan=4, sticky="w", pady=6
        )

        self.rows_var = tk.StringVar(value="9")
        self.cols_var = tk.StringVar(value="9")
        self.mines_var = tk.StringVar(value="10")

        self._add_field("Baris", self.rows_var, 0)
        self._add_field("Kolom", self.cols_var, 1)
        self._add_field("Ranjau", self.mines_var, 2)

        self.select_difficulty("easy")

    def _add_field(self, label, variable, row):
        tk.Label(self.custom_frame, text=label + ":").grid(
            row=row, column=0, sticky="w", pady=2
        )

        entry = tk.Entry(
            self.custom_frame,
            textvariable=variable,
            width=8
        )
        entry.grid(row=row, column=1, sticky="w", padx=8, pady=2)

    def select_difficulty(self, key):
        self.selected_difficulty = key

        for button_key, button in self.difficulty_buttons.items():
            if button_key == key:
                button.config(relief="sunken")
            else:
                button.config(relief="raised")

        if key == "custom":
            self.info_label.config(
                text="Masukkan ukuran papan dan jumlah ranjau sendiri."
            )
            self._set_custom_fields("normal")
            return

        for option_key, label, settings in Difficulty.options():
            if option_key == key and settings is not None:
                self.rows_var.set(str(settings.rows))
                self.cols_var.set(str(settings.cols))
                self.mines_var.set(str(settings.mines))
                self.info_label.config(text=str(settings))
                break

        self._set_custom_fields("disabled")

    def _set_custom_fields(self, state):
        for widget in self.custom_frame.winfo_children():
            if isinstance(widget, tk.Entry):
                widget.config(state=state)

    def get_settings(self):
        if self.selected_difficulty != "custom":
            for key, label, settings in Difficulty.options():
                if key == self.selected_difficulty:
                    return settings

        return InputValidator.custom_settings(
            self.rows_var.get(),
            self.cols_var.get(),
            self.mines_var.get()
        )
