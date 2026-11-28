import tkinter as tk
from tkinter import *
from cell import Cell
from player import Player, statusPanel

import setting
import util

#cell game
root=Tk()

root.configure(bg="black")

root.geometry(f"{setting.WIDTH}x{setting.HEIGHT}")

root.title("minesweeper")

root.resizable(False,False)

topframe = Frame(
    root,
    bg="black",
    width=setting.WIDTH,
    height=util.height_prct(25)
)
topframe.place(x=0, y=0)

#Header UI 2
player1 = Player("Player 1")
player2 = Player("Player 2")

score_label1 = tk.Label(
    topframe,
    text =f"{player1.name}: {player1.get_score()} points",
    font = ("Aptos", 12, "bold"),
    fg = "white",
    bg = "black"
)
score_label1.pack(side = "left", padx = 10, pady = 2)

score_label2 = tk.Label(
    topframe,
    text =f"{player2.name}: {player2.get_score()} points",
    font = ("Aptos", 12, "bold"),
    fg = "white",
    bg = "black"
)
score_label2.pack(side = "left", padx = 10, pady = 2)

players = [player1, player2]
current_player_index = 0

def current_player():
    return players[current_player_index]

def refresh_score_labels():
    score_label1.config(text = f"{player1.name}: {player1.get_score()} points")
    score_label2.config(text = f"{player2.name}: {player2.get_score()} points")

def on_reveal(result):
    global current_player_index
    if result == "ignored":
        return
    elif result == "mine":
        current_player().lose_points(1)
    else:
        current_player().add_points(1)
    current_player_index = 1 - current_player_index
    refresh_score_labels()

Cell.on_reveal_callback = on_reveal

leftframe=Frame(
    root,
    bg="black",
    width=util.width_prct(25),
    height=util.height_prct(75)
)
leftframe.place(x=0,y=util.height_prct(25))

centerframe=Frame(
    root,
    bg="black",
    width=util.width_prct(75),
    height=util.height_prct(75)
)
centerframe.place(x=util.width_prct(25),y=util.height_prct(25))

for x in range (setting.colom):
    for y in range(setting.baris):
        c=Cell(x,y)
        c.create_btn_object(centerframe)
        c.cell_btn_object.grid(
            column=x,row=y
        )

Cell.randommine()

root.mainloop()
