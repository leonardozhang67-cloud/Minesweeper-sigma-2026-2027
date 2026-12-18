import tkinter as tk

# Fonts so you dont have to change every single one independently
FONT = "Aptos"
SIZE_BIG = 12
SIZE_SMALL = 10

# Point system, adds remove and returns score
class Player:
    def __init__(self, name):
        self.name = name
        self._score = 0
    def add_points(self, amount=1):
        self._score += amount
    def lose_points(self, amount=1):
        self._score -= amount
    def get_score(self):
        return self._score
    def result(self):
        return f"{self.name}: {self.get_score()} points"

# Little display bar at the top, who turn it is and the one line messages
# Only displays (Why it inherits tk.Frame)
class StatusPanel(tk.Frame):
    def __init__(self, parent, on_menu=None):
        super().__init__(parent, padx=10, pady=10, width=230, bg="#eeeeee")
        self.pack_propagate(False)

        self.score_label = tk.Label(
            self, font=(FONT, SIZE_BIG, "bold"), width=22,
            justify="left", anchor="w", bg="#eeeeee"
        )
        self.score_label.pack(side="top", fill="x", pady=(4, 16))

        self.turn_label = tk.Label(
            self, font=(FONT, SIZE_SMALL), width=22,
            justify="left", anchor="w", bg="#eeeeee"
        )
        self.turn_label.pack(side="top", fill="x", pady=(0, 12))

        self.message_label = tk.Label(
            self, font=(FONT, SIZE_SMALL), fg="black", width=22,
            justify="left", anchor="nw", wraplength=190, bg="#eeeeee"
        )
        self.message_label.pack(side="top", fill="x", pady=(0, 12))

        if on_menu is not None:
            tk.Button(self, text="Back to Menu", command=on_menu).pack(
                side="bottom", fill="x", padx=2, pady=6
            )

    # Displays every reveal and reflects message
    def update_status(self, players, current_player, message):
        self.score_label.config(text="\n\n".join(p.result() for p in players))
        self.turn_label.config(text=f"Turn: {current_player.name}")
        self.message_label.config(text=message)
