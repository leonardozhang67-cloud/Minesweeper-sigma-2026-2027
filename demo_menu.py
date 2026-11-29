import tkinter as tk
from tkinter import messagebox

from menu_screen import MenuScreen


def start_game(player1, player2, settings):
    messagebox.showinfo(
        "Pengaturan diterima",
        f"{player1} vs {player2}\\n{settings}"
    )


root = tk.Tk()
root.title("Minesweeper - Test Menu")
MenuScreen(root, start_game, root.destroy).pack()
root.mainloop()
