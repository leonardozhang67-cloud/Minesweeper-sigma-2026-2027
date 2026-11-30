import tkinter as tk

# Fonts so you dont have to change every single one independently
font = "Aptos"
size_big = 12
size_small = 10

# Point system, adds remove and returns score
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

# Little display bar at the top, who turn it is and the one line messages
# Only displays (Why it inherits tk.Frame)
class status_panel(tk.Frame):
    def __init__(self, parent, on_menu):
        super().__init__(parent)
        # Player 1 | Player 2
        self.score_label = tk.Label(self, font = (font, size_big, "bold"))
        self.score_label.pack(side = "left", padx = 10, pady = 6)
        # Turn: Player 1
        self.turn_label = tk.Label(self, font = (font, size_small))
        self.turn_label.pack(side = "left", padx = 10, pady = 6)
        # Player 1 hit mine!
        self.message_label = tk.Label(self, font = (font, size_small), fg = "black")
        self.message_label.pack(side = "left", padx = 10, pady = 6)
        # Back to menu display
        self.menu_button = tk.Button(self, text ="Back to Menu", command = on_menu)
        self.menu_button.pack(side = "right", padx = 10, pady = 6)
    
    # Displays every reveal and reflects message
    def update_status(self, players, current_player, message):
        score_text = "  |  ".join(p.result() for p in players)
        self.score_label.config(text = score_text)
        self.turn_label.config(text = f"Turn: {current_player.name}")
        self.message_label.config(text = message)

# The brain
class game_controller:
    def __init__(self, parent_frame, cell_class, on_menu = None, player1_name = "Player 1", player2_name = "Player 2"):
        # Stores players name in a list
        self.players = [Player(player1_name), Player(player2_name)]
        self._current_index = 0 # Index for turns

        self.status = status_panel(parent_frame, on_menu = on_menu)
        self.status.pack(side = "left", padx = 10, pady = 2)
        # Initial state before anything is clicked
        self.status.update_status(self.players, self.current_player(), "Game started!")
        
        cell_class.on_reveal_callback = self.on_reveal
    
    # Easier to read
    def current_player(self):
        return self.players[self._current_index]

    # Cell clicked = 3 options
    def on_reveal(self, result):
        if result == "ignored":
            return
        elif result == "mine":
            self.current_player().lose_points(1)
            message = f"{self.current_player().name} hit a mine"
        elif result == "safe":
            self.current_player().add_points(1)
            message = f"{self.current_player().name} revealed a safe cell"
        
        # Swap turns, 1 becomes 0, 0 becomes 1
        self._current_index = 1 - self._current_index
        # Refresh status panel
        self.status.update_status(self.players, self.current_player(), message)
