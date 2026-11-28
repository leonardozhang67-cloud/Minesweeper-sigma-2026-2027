class BoardLimits:
    """Menentukan batas ukuran papan dan jumlah ranjau."""

    MIN_ROWS = 5
    MAX_ROWS = 24
    MIN_COLS = 5
    MAX_COLS = 30

    @staticmethod
    def max_mines(rows, cols):
        # Sisakan minimal 9 kotak yang bukan ranjau.
        return rows * cols - 9

    @classmethod
    def validate(cls, rows, cols, mines):
        if not cls.MIN_ROWS <= rows <= cls.MAX_ROWS:
            raise ValueError(
                f"Baris harus antara {cls.MIN_ROWS} dan {cls.MAX_ROWS}."
            )

        if not cls.MIN_COLS <= cols <= cls.MAX_COLS:
            raise ValueError(
                f"Kolom harus antara {cls.MIN_COLS} dan {cls.MAX_COLS}."
            )

        maximum = cls.max_mines(rows, cols)
        if not 1 <= mines <= maximum:
            raise ValueError(f"Ranjau harus antara 1 dan {maximum}.")
