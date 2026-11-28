import tkinter as tk

# Fonts so you dont have to change every single one independently
font = "Aptos"
size_big = 12
size_small = 10

class Player:
    def __init__(self, name):
        self.name = name
        self._score = 0
    def add_points(self, amount):
        self._score += amount
    def lose_points(self, amount):
        self._score -= amount
    def get_score(self):
        return self._score
    def result(self):
        return f"{self.name}: {self.get_score()} points"

class statusPanel(tk.Frame):
    def __init__(self, parent, on_menu):
        super().__init__(parent)
        self.score_label = tk.Label(self, font = (font, size_big, "bold"))
        self.score_label.pack(side = "left", padx = 10, pady = 6)

        self.turn_label = tk.Label(self, font = (font, size_small))
        self.turn_label.pack(side = "left", padx = 10, pady = 6)

        self.message_label = tk.Label(self, font = (font, size_small), fg = "black")
        self.message_label.pack(side = "left", padx = 10, pady = 6)

        self.menu_button = tk.Button(self, text ="Back to Menu", command = on_menu)
        self.menu_button.pack(side = "right", padx = 10, pady = 6)
    def update_status(self, players, current_player, message):
        score_text = "  |  ".join(p.result() for p in players)
        self.score_label.config(text = score_text)
        self.turn_label.config(text = f"Turn: {current_player.name}")
        self.message_label.config(text = message)
