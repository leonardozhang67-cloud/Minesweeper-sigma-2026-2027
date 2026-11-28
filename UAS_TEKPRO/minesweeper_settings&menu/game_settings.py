class GameSettings:
    """Menyimpan pengaturan ukuran papan dan jumlah ranjau."""

    def __init__(self, rows, cols, mines, label="Custom"):
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.label = label

    def __str__(self):
        return f"{self.label}: {self.rows}x{self.cols}, {self.mines} ranjau"
