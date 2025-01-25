import fcntl
import os
import subprocess
import sys
import threading
from tkinter import *
from tkinter import messagebox

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.abspath(relative_path)

LOCK_FILE = resource_path("bot.lock")

def is_bot_running():
    """
    Checks if the bot is already running by attempting to acquire a lock.
    """
    try:
        with open(LOCK_FILE, "w") as lock_file:
            fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
    except BlockingIOError:
        return True
    
def LaunchKero():
    if is_bot_running():
        messagebox.showerror("Error", "Kero bot is already launched!")
        return
    try:
        main_path = resource_path("main.py")
        subprocess.run(["python3", main_path])
        messagebox.showinfo("Successfully Launched", "Kero has successfully launched!")
    except Exception as e:
        print(f"ERROR FOUND!: {e}")
        
def onKeroPress():
    thread = threading.Thread(target=LaunchKero)
    thread.daemon = True
    thread.start()
    
win = Tk()
win.title("Hero Launcher")

text = Label(win,text="Welcome to Hero Launcher!")

kero = Button(win, text="Launch Kero", height=5, width=20, command=onKeroPress)

text.pack()
kero.pack()

win.mainloop()