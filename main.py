"""Application entry point."""

import tkinter as tk

from game_flow import GameFlow

def main():
    root = tk.Tk()
    GameFlow(root)
    root.mainloop()

if __name__ == "__main__":
    main()
