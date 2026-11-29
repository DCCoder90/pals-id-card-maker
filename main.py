"""
main.py – Entry point for the PALS ID Card Generator.
"""

import tkinter as tk
from app import IDCardApp


def main() -> None:
    root = tk.Tk()
    IDCardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
