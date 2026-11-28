from game_settings import GameSettings


class Difficulty:
    """Pilihan tingkat kesulitan permainan."""

    EASY = GameSettings(9, 9, 10, "Easy")
    MEDIUM = GameSettings(16, 16, 40, "Medium")
    HARD = GameSettings(16, 30, 99, "Hard")

    @classmethod
    def options(cls):
        return [
            ("easy", "Easy (9x9, 10 ranjau)", cls.EASY),
            ("medium", "Medium (16x16, 40 ranjau)", cls.MEDIUM),
            ("hard", "Hard (16x30, 99 ranjau)", cls.HARD),
            ("custom", "Custom", None)
        ]
