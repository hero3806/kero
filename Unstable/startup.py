import fcntl
import os
import signal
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
    if not os.path.exists("bot.pid"):
        return False
    try:
        with open(LOCK_FILE, "w") as lock_file:
            fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
    except BlockingIOError:
        return True
    
def StopKero():
    try:
        with open("bot.pid", "r") as f:
            pid = int(f.read().strip())

        os.kill(pid, signal.SIGTERM)
        os.remove("bot.pid")  # Remove PID file after stopping

        messagebox.showinfo("Success", "Kero has been stopped successfully!")
    except FileNotFoundError:
        messagebox.showerror("Error", "Kero is not running or bot.pid is missing!")
    except ProcessLookupError:
        messagebox.showerror("Error", "Process not found. Removing stale PID file.")
        os.remove("bot.pid")  # Clean up if process doesn't exist
    except Exception as e:
        messagebox.showerror("Error", f"Could not stop Kero: {e}")
    
    update_buttons()
    
def LaunchKero():
    if is_bot_running():
        messagebox.showerror("Error", "Kero bot is already launched!")
        return
    try:
        main_path = resource_path("startup.py")
        process = subprocess.Popen(["python3", main_path])
        
        with open("bot.pid", "w") as f:
            f.write(str(process.pid))
        messagebox.showinfo("Successfully Launched", "Kero has successfully launched!")
    except Exception as e:
        print(f"ERROR FOUND!: {e}")
        
    update_buttons()
        
def onKeroPress():
    thread = threading.Thread(target=LaunchKero)
    thread.daemon = True
    thread.start()

def update_buttons():
    """Enable or disable buttons based on bot status."""
    if is_bot_running():
        stop.config(state=NORMAL)
    else:
        stop.config(state=DISABLED)
    
win = Tk()
win.title("Hero Launcher")

text = Label(win,text="Welcome to Hero Launcher!")

kero = Button(win, text="Launch Kero", height=5, width=20, command=onKeroPress)
stop = Button(win, text="Stop Kero", height=5, width=20, command=StopKero)

text.pack()
kero.pack()
stop.pack()

update_buttons()

win.mainloop()