import tkinter as tk
from tkinter import ttk

from difficulty import Difficulty
from input_validator import InputValidator


class SettingsForm(tk.LabelFrame):
    """Form untuk memilih preset atau mengisi pengaturan Custom."""

    def __init__(self, master):
        super().__init__(master, text="Pengaturan Permainan", padx=12, pady=10)

        self.difficulty_var = tk.StringVar(value="easy")
        self.rows_var = tk.StringVar(value="9")
        self.cols_var = tk.StringVar(value="9")
        self.mines_var = tk.StringVar(value="10")

        tk.Label(self, text="Tingkat kesulitan:").grid(
            row=0, column=0, sticky="w", pady=4
        )

        labels = [item[1] for item in Difficulty.options()]
        self.difficulty_box = ttk.Combobox(
            self,
            textvariable=self.difficulty_var,
            values=[item[0] for item in Difficulty.options()],
            state="readonly",
            width=12
        )
        self.difficulty_box.grid(row=0, column=1, sticky="w", padx=8)
        self.difficulty_box.current(0)
        self.difficulty_box.bind("<<ComboboxSelected>>", self._change_difficulty)

        self.custom_frame = tk.Frame(self)
        self.custom_frame.grid(row=1, column=0, columnspan=2, sticky="w", pady=6)

        self._add_field("Baris", self.rows_var, 0)
        self._add_field("Kolom", self.cols_var, 1)
        self._add_field("Ranjau", self.mines_var, 2)

        self._change_difficulty()

    def _add_field(self, label, variable, row):
        tk.Label(self.custom_frame, text=label + ":").grid(
            row=row, column=0, sticky="w", pady=2
        )
        tk.Entry(self.custom_frame, textvariable=variable, width=8).grid(
            row=row, column=1, sticky="w", padx=8, pady=2
        )

    def _change_difficulty(self, event=None):
        is_custom = self.difficulty_var.get() == "custom"

        for widget in self.custom_frame.winfo_children():
            if isinstance(widget, tk.Entry):
                widget.config(state="normal" if is_custom else "disabled")

        if not is_custom:
            for key, label, settings in Difficulty.options():
                if key == self.difficulty_var.get() and settings is not None:
                    self.rows_var.set(str(settings.rows))
                    self.cols_var.set(str(settings.cols))
                    self.mines_var.set(str(settings.mines))
                    break

    def get_settings(self):
        selected = self.difficulty_var.get()

        for key, label, settings in Difficulty.options():
            if key == selected and settings is not None:
                return settings

        return InputValidator.custom_settings(
            self.rows_var.get(),
            self.cols_var.get(),
            self.mines_var.get()
        )
