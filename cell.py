#https://youtu.be/pPGv3qRSGRk?si=ahj9c0NTjTTL3tJr

from tkinter import Button
import random
import setting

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
    all=[]
    on_reveal_callback = None
    before_reveal_callback = None

    def __init__(self,x,y, is_mine=False):
        self.is_mine = is_mine
        self.is_mine_candidate=False
        self.btn_object=None
        self.isopened=False
        self.x=x
        self.y=y

        Cell.all.append(self)

    def create_btn_object(self,location):
        btn = Button(
            location,
            width=2,
            height=1,
            bg=COLOR_CLOSED,
            font=("arial", 10, "bold")
        )#WARNING BTN 3 BISA JADI 2 BAHKAN 4 SESUAI MOUSE
        btn.bind("<Button-1>", self.leftclick)#untuk menentukan ini left click
        btn.bind("<Button-3>", self.rightclick)#untuk menentukan ini right click
        self.cell_btn_object=btn
 
    def leftclick(self, event):
        #print(event)
        #print("i am left click")
        if self.isopened or self.is_mine_candidate:
            if Cell.on_reveal_callback:
                Cell.on_reveal_callback("ignored")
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
            Cell.on_reveal_callback(result)

        #cancel klick kiri dan kanan kalau sudah terbuka
        self.cell_btn_object.unbind("<Button-1>")
        self.cell_btn_object.unbind("<Button-3>")#WARNING BTN 3 BISA JADI 2 BAHKAN 4 SESUAI MOUSE

    def getcellbyaxis(self,x,y):
        #return a cell object base on value x,y
        for cell in Cell.all:
            if cell.x == x and cell.y == y:
                return cell 

    def showmine(self):
        self.isopened=True
        self.cell_btn_object.configure(bg=COLOR_MINE, text="💣")

    @property#dipakai supaya fungsi bisa dipanggil seperti variabel biasa tanpa tanda kurung tetapi nilainya tetap dihitung otomatis saat di panggil
    def surrounded_cell(self):
        cells=[
            self.getcellbyaxis(self.x-1,self.y-1),
            self.getcellbyaxis(self.x-1,self.y),
            self.getcellbyaxis(self.x-1,self.y+1),
            self.getcellbyaxis(self.x,self.y-1),
            self.getcellbyaxis(self.x+1,self.y-1),
            self.getcellbyaxis(self.x+1,self.y),
            self.getcellbyaxis(self.x+1,self.y+1),
            self.getcellbyaxis(self.x,self.y+1)
        ]
        cells=[cell for cell in cells if cell is not None]
        return cells

    @property
    def surrounded_cell_mine_length(self):
        counter=0
        for cell in self.surrounded_cell:
            if cell.is_mine:
                counter += 1

        return counter    

    def showcell(self):
        if self.isopened:
            return
        self.isopened=True
        self.cell_btn_object.configure(text=self.surrounded_cell_mine_length, bg=COLOR_OPENED, fg=NUMBER_COLORS[self.surrounded_cell_mine_length] if self.surrounded_cell_mine_length > 0 else "black")
        self.is_mine_candidate=False

        self.cell_btn_object.unbind("<Button-1>")
        self.cell_btn_object.unbind("<Button-3>")#WARNING BTN 3 BISA JADI 2 BAHKAN 4 SESUAI MOUSE

        #cek kalau tetangga 0 masih ada 0 dan di buka
        if self.surrounded_cell_mine_length == 0:
            for cell_obj in self.surrounded_cell:
                if (not cell_obj.isopened and not cell_obj.is_mine
                        and not cell_obj.is_mine_candidate):
                    cell_obj.showcell()

    def rightclick(self,event):
        #print(event)
        #print("i am right click")
        if self.isopened:
            return
        if not self.is_mine_candidate:
            self.cell_btn_object.configure(
                bg=COLOR_FLAG
            )
            self.is_mine_candidate=True
        else:#fungsinya untuk 2x right click ke default color
            self.cell_btn_object.configure(
                bg=COLOR_CLOSED 
            )
            self.is_mine_candidate=False

    @staticmethod#buat ga ush ada self tujuannya untuk menaruh fungsi bantu yang masih berkaitan dengan konsep class tsb, tetapi tidak bergantung atau mengubah data.state tertentu
    def randommine():
        pickedcell = random.sample(Cell.all, setting.jumlahmines)
        for pickedcell in pickedcell:
            pickedcell.is_mine=True

    def __repr__(self):#untuk bisa di baca oleh manusia awalnya dalam bentuk robot misal 000100101010
        return f"cell({self.x},{self.y})"
