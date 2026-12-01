#https://youtu.be/pPGv3qRSGRk?si=ahj9c0NTjTTL3tJr

import random
import tkinter as tk


COLOR_CLOSED = "#4a90d9"      # cell belum dibuka
COLOR_OPENED = "#e8e8e8"      # cell sudah dibuka
COLOR_FLAG = "orange"
COLOR_MINE = "red"

#palet warna untuk buka
NUMBER_COLORS = {
    1: "#1976d2", 2: "#388e3c", 3: "#d32f2f", 4: "#7b1fa2",
    5: "#ff8f00", 6: "#00838f", 7: "#212121", 8: "#757575",
}

class Cell:
    all = []
    on_reveal_callback = None
    before_reveal_callback = None

    def __init__(self, x, y, is_mine=False):
        self.x = x
        self.y = y
        self.is_mine = is_mine
        self.is_mine_candidate = False
        self.isopened = False
        self.cell_btn_object = None
        Cell.all.append(self)

    def create_btn_object(self, location):
        button = tk.Button(
            location, width=2, height=1, bg=COLOR_CLOSED,
            font=("Arial", 10, "bold"), padx=0, pady=0,
            relief="raised", command=self.leftclick,
        )
        button.bind("<Button-3>", self.rightclick)
        self.cell_btn_object = button

    def leftclick(self, _event=None):
        if self.isopened or self.is_mine_candidate:
            if Cell.on_reveal_callback:
                Cell.on_reveal_callback("ignored", self)
            return
        if Cell.before_reveal_callback:
            Cell.before_reveal_callback(self)
        if self.is_mine:
            self.showmine()
            result = "mine"
        else:
            self.showcell()
            result = "safe"
        if Cell.on_reveal_callback:
            Cell.on_reveal_callback(result, self)

    def getcellbyaxis(self, x, y):
        #return a cell object base on value x,y
        for cell in Cell.all:
            if cell.x == x and cell.y == y:
                return cell
        return None

    def showcell(self):
        if self.isopened or self.is_mine: # BASE CASE 1
            return
        self.isopened = True
        count = self.surrounded_cell_mine_length
        self.cell_btn_object.configure(
            text=str(count) if count else "",
            bg=COLOR_OPENED,
            fg=NUMBER_COLORS.get(count, "black"),
            relief="sunken",
        )
        self.is_mine_candidate = False   
        self._disable_clicks()

        # Flood-open empty areas. The game awards points for the player's one
        # direct click; these automatic openings do not create extra turns.
        if count == 0: # BASE CASE 2
            for neighbor in self.surrounded_cell: # kalau angka 0
                if not neighbor.isopened and not neighbor.is_mine_candidate:
                    neighbor.showcell() #RECURSIVE CASE

    @property#dipakai supaya fungsi bisa dipanggil seperti variabel biasa tanpa tanda kurung tetapi nilainya tetap dihitung otomatis saat di panggil
    def surrounded_cell(self):
        return [
            cell for cell in (
                self.getcellbyaxis(self.x + dx, self.y + dy)
                for dx, dy in (
                    (-1, -1), (-1, 0), (-1, 1), (0, -1),
                    (0, 1), (1, -1), (1, 0), (1, 1),
                )
            ) if cell is not None
        ]

    @property  #Encapsulation
    def surrounded_cell_mine_length(self):
        return sum(cell.is_mine for cell in self.surrounded_cell)

    def _disable_clicks(self):
        if self.cell_btn_object is not None:
            # Left clicks use the Button's command, which runs after Tk has
            # finished its press/release animation. Clearing it keeps opened
            # cells from receiving another button action.
            self.cell_btn_object.configure(command="")
            self.cell_btn_object.unbind("<Button-3>")

    def showmine(self):
        self.isopened = True
        self.cell_btn_object.configure(bg=COLOR_MINE, text="💣")
        self._disable_clicks()



    def rightclick(self, _event=None):
        if self.isopened:
            return
        self.is_mine_candidate = not self.is_mine_candidate
        self.cell_btn_object.configure(
            bg=COLOR_FLAG if self.is_mine_candidate else COLOR_CLOSED
        )

    @staticmethod#buat ga ush ada self tujuannya untuk menaruh fungsi bantu yang masih berkaitan dengan konsep class tsb, tetapi tidak bergantung atau mengubah data.state tertentu
    def randommine(mine_count):
        if mine_count < 0 or mine_count > len(Cell.all):
            raise ValueError("Mine count must fit on the board.")
        for cell in random.sample(Cell.all, mine_count):
            cell.is_mine = True

    def __repr__(self):#untuk bisa di baca oleh manusia awalnya dalam bentuk robot misal 000100101010
        return f"Cell({self.x}, {self.y})"
