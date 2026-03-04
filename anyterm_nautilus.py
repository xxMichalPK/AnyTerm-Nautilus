import subprocess
import sys
from typing import Any, List

import dbus
import gi

gi.require_version("GObject", "2.0")
from gi.repository import GObject, Nautilus

PROCESSNAME = "x-terminal-emulator" # This should hold the name of the default terminal if not change to your preferred one

def log(*vals: Any):
    print("AnyTerm-Nautilus:", *vals, file=sys.stderr)

# https://lazka.github.io/pgi-docs/
# https://blog.victor.co.zm/custom-nautilus-context-menu-python-extension
class AnyTermExtensionProvider(GObject.GObject, Nautilus.MenuProvider):
    def __init__(self):
        super().__init__()

        self.conn = dbus.SessionBus()

    def on_open_current(self, menu: Nautilus.MenuItem, folder: Nautilus.FileInfo):
        path = folder.get_location().get_path() if folder is not None else "."
        args = '--working-directory'

        subprocess.Popen([PROCESSNAME, args, path], shell=False)
    
    def on_open_selected(self, menu: Nautilus.MenuItem, file: Nautilus.FileInfo):
        path = file.get_location().get_path()
        args = '--working-directory'

        subprocess.Popen([PROCESSNAME, args, path], shell=False)

    # Handle right-click on background (empty space)
    def get_background_items(self, current_folder) -> List[Nautilus.MenuItem]:
        item = Nautilus.MenuItem(
            name="AnyTermExtensionProvider::OpenCurrentInTerminal",
            label=("Open in Terminal"),
        )

        item.connect("activate", self.on_open_current, current_folder)

        return [item]

    # Show the menu only on clicking a single directory
    def get_file_items(self, files: List[Nautilus.FileInfo]) -> List[Nautilus.MenuItem]:
        if len(files) != 1 or not files[0].is_directory():
            return []
        
        item = Nautilus.MenuItem(
            name="AnyTermExtensionProvider::OpenSelectedInTerminal",
            label=("Open in Terminal"),
        )

        item.connect("activate", self.on_open_selected, files[0])

        return [item]
