from board_limits import BoardLimits
from game_settings import GameSettings


class InputValidator:
    """Memeriksa nama pemain dan pengaturan Custom."""

    @staticmethod
    def player_name(name, default_name):
        name = name.strip()

        if name == "":
            return default_name

        return name

    @staticmethod
    def custom_settings(rows_text, cols_text, mines_text):
        try:
            rows = int(rows_text.strip())
            cols = int(cols_text.strip())
            mines = int(mines_text.strip())
        except ValueError:
            raise ValueError(
                "Baris, kolom, dan ranjau harus diisi dengan angka bulat."
            ) from None

        BoardLimits.validate(rows, cols, mines)
        return GameSettings(rows, cols, mines, "Custom")
