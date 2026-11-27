import tkinter as tk
from tkinter import *
from cell import Cell

import setting
import util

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