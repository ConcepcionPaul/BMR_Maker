# cosmetics_bmr/app.py
import tkinter as tk
from controller import BMRController

def main():
    root = tk.Tk()
    app = BMRController(root)
    root.mainloop()

if __name__ == "__main__":
    main()