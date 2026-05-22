import os
import winshell
from win32com.client import Dispatch

def create_startup_shortcut():
    # Path to your main.py
    script_path = r"E:\Project Jarvis\main.py"
    # Path to pythonw.exe (this runs python scripts without a console window)
    pythonw_path = os.path.join(os.path.dirname(os.environ['PYTHONHOME'] if 'PYTHONHOME' in os.environ else os.path.dirname(os.popen('where python').read().strip().split('\n')[0])), 'pythonw.exe')
    
    # If the above fails to find pythonw, we'll try a common path or just use the current executable
    import sys
    pythonw_path = sys.executable.replace('python.exe', 'pythonw.exe')

    startup_path = winshell.startup()
    shortcut_path = os.path.join(startup_path, "Jarvis.lnk")
    
    shell = Dispatch('WScript.Shell')
    shortcut = shell.CreateShortCut(shortcut_path)
    shortcut.Targetpath = pythonw_path
    shortcut.Arguments = f'"{script_path}"'
    shortcut.WorkingDirectory = r"E:\Project Jarvis"
    shortcut.IconLocation = pythonw_path
    shortcut.Description = "Jarvis PC Assistant"
    shortcut.save()
    
    print(f"Shortcut created in startup folder: {shortcut_path}")

if __name__ == "__main__":
    # create_startup_shortcut()
