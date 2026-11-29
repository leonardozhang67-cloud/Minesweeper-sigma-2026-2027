import tkinter as tk
from tkinter import *
from cell import Cell
from Player import Player, statusPanel

import setting
import util

#cell game
root=Tk()

root.configure(bg="black")

root.geometry(f"{setting.WIDTH}x{setting.HEIGHT}")

root.title("minesweeper")

#root.resizable(False,False)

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
players = [player1, player2]
current_player_index = 0

def current_player():
    return players[current_player_index]

status = statusPanel(topframe, on_menu=lambda: print("Back to Menu clicked"))
status.pack(side = "left", padx = 10, pady = 2)
status.update_status(players, current_player(), "Game started!")

def on_reveal(result):
    global current_player_index

    if result == "ignored":
        return
    elif result == "mine":
        current_player().lose_points(1)
        message = f"{current_player().name} hit a mine!"
    else:
        current_player().add_points(1)
        message = f"{current_player().name} revealed a safe cell!"
    current_player_index = 1 - current_player_index
    status.update_status(players, current_player(), message)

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
