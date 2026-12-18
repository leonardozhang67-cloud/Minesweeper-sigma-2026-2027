import tkinter as tk

from board import Board
from menu_screen import MenuScreen
from Player import Player, StatusPanel

class ResultScreen(tk.Frame):
    def __init__(self, master, players, settings, on_menu):
        super().__init__(master, padx=36, pady=30)
        top_score = max(p.get_score() for p in players)
        winners = [p.name for p in players if p.get_score() == top_score]
        if len(winners) == 1:
            winner_text = f"Winner: {winners[0]}!"
        else:
            winner_text = "It's a tie between " + ", ".join(winners) + "!"

        tk.Label(self, text="BOARD CLEARED!", font=("Arial", 24, "bold")).pack(
            pady=(0, 18)
        )
        tk.Label(self, text="\n".join(p.result() for p in players),
                 font=("Arial", 16), justify="center").pack(pady=8)
        tk.Label(self, text=winner_text, font=("Arial", 20, "bold")).pack(
            pady=14
        )
        tk.Label(self, text=str(settings), font=("Arial", 11)).pack(pady=4)
        tk.Button(self, text="Back to Menu", width=18, command=on_menu).pack(
            pady=(20, 0)
        )

class GameFlow:
    """Own the screen transitions and award one point per direct reveal."""
    def __init__(self, root):
        self.root = root
        self.root.title("Minesweeper Versus")
        self.root.configure(bg="#eeeeee")
        self.root.geometry("1050x720")
        self.root.minsize(800, 600)
        self.screen = None
        self.show_menu()
    def _clear_screen(self):
        if self.screen is not None:
            self.screen.destroy()
        self.screen = None
    def show_menu(self):
        self._clear_screen()
        self.root.geometry("560x650")
        self.screen = MenuScreen(
            self.root, on_start=self.start_game, on_exit=self.root.destroy
        )
        self.screen.pack(fill="both", expand=True)
    def start_game(self, player_names, settings):
        self._clear_screen()
        width = min(1700, max(1000, settings.cols * 38 + 350))
        height = min(1100, max(650, settings.rows * 32 + 130))
        self.root.geometry(f"{width}x{height}")

        self.players = [Player(name) for name in player_names]
        self.current_player_index = 0
        self.settings = settings
        self.screen = tk.Frame(self.root, bg="#eeeeee")
        self.screen.pack(fill="both", expand=True)

        self.status = StatusPanel(self.screen, on_menu=self.show_menu)
        self.status.pack(side="left", fill="y", padx=(0, 8), pady=8)
        self.status.update_status(self.players, self.current_player(), "Game started!")

        divider = tk.Frame(self.screen, width=2, bg="#b7c1cc")
        divider.pack(side="left", fill="y", pady=12)

        board_area = tk.Frame(self.screen, bg="#eeeeee")
        board_area.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        self.board = Board(board_area, settings, self.handle_reveal)
        self.board.pack(expand=True)
    def current_player(self):
        return self.players[self.current_player_index]
    def handle_reveal(self, result, _cell):
        if result == "ignored":
            return
        player = self.current_player()
        if result == "mine":
            player.lose_points(1)
            message = f"{player.name} hit a mine and lost 1 point."
        else:
            player.add_points(1)
            message = f"{player.name} revealed a safe cell and earned 1 point."
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        if self.board.is_cleared:
            self.show_results()
            return
        self.status.update_status(self.players, self.current_player(), message)
    def show_results(self):
        self._clear_screen()
        self.root.geometry("560x430")
        self.screen = ResultScreen(
            self.root, self.players, self.settings, self.show_menu
        )
        self.screen.pack(fill="both", expand=True)
