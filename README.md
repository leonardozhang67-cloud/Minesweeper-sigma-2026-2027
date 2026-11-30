# Minesweeper-sigma-2026-2027
### UAS Tekpro

A Tkinter 1v1 Minesweeper game where two players take turns.

## How the files fit together

- `main.py` starts the Tkinter app.
- `menu_screen.py`, `settings_form.py`, `difficulty.py`, `input_validator.py`, `board_limits.py`, and `game_settings.py` collect and validate player names and board settings.
- `cell.py` draws each clickable cell, handles flags, and opens connected empty cells.
- `board.py` builds the shared board, places the selected number of mines, guarantees the game's first reveal is safe, and detects when all safe cells are open.
- `Player.py` stores player scores and draws the score/turn status panel.
- `game_flow.py` connects the menu, board, alternating turns, scoring, and winner screen.
- `demo_menu.py` is an optional standalone preview of the menu; run it only to test the menu by itself.

## Rules

- Two players share one board and take turns on valid cell reveals.
- The first valid reveal of the game is safe.
- A directly revealed safe cell earns the current player 1 point. Automatically opened neighboring cells do not give extra points.
- Revealing a mine costs the current player 1 point.
- A flagged cell cannot be revealed until it is unflagged. Flagging does not use a turn.
- The game ends when all safe cells have been revealed. The higher score wins; equal scores are a tie.
