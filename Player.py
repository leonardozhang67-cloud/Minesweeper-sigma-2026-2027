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
        super().__init__(parent, padx=8, pady=4)
        # Player 1 | Player 2
        self.score_label = tk.Label(self, font=(FONT, SIZE_BIG, "bold"))
        self.score_label.pack(side="left", padx=10, pady=6)
        # Turn: Player 1
        self.turn_label = tk.Label(self, font=(FONT, SIZE_SMALL))
        self.turn_label.pack(side="left", padx=10, pady=6)
        # Player 1 hit mine!
        self.message_label = tk.Label(self, font=(FONT, SIZE_SMALL), fg="black")
        self.message_label.pack(side="left", padx=10, pady=6)
        # Back to menu display
        if on_menu is not None:
            tk.Button(self, text="Back to Menu", command=on_menu).pack(
                side="right", padx=10, pady=6
            )

    # Displays every reveal and reflects message
    def update_status(self, players, current_player, message):
        self.score_label.config(text="  |  ".join(p.result() for p in players))
        self.turn_label.config(text=f"Turn: {current_player.name}")
        self.message_label.config(text=message)
