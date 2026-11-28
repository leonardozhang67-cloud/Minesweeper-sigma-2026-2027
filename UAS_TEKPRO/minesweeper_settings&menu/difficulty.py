from game_settings import GameSettings


class Difficulty:
    """Menyediakan pengaturan preset tingkat kesulitan."""

    EASY = GameSettings(9, 9, 10, "Easy")
    MEDIUM = GameSettings(16, 16, 40, "Medium")
    HARD = GameSettings(16, 30, 99, "Hard")

    @classmethod
    def options(cls):
        return [
            ("easy", "Easy", cls.EASY),
            ("medium", "Medium", cls.MEDIUM),
            ("hard", "Hard", cls.HARD),
            ("custom", "Custom", None)
        ]
