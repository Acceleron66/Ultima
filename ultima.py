#!/usr/bin/env python3

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import psutil
except ImportError:
    psutil = None


APP_NAME = "Ultima"
VERSION = "0.1.0"
ACCENT = "#f4a62a"
BG = "#101419"
PANEL = "#192129"
PANEL_ALT = "#202b35"
FG = "#e8edf2"
MUTED = "#9aa8b5"
GREEN = "#82c995"
RED = "#e77b73"


class GuillotineApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME}  |  v{VERSION}")
        self.geometry("1080x700")
        self.minsize(820, 560)
        self.configure(bg=BG)

        self.current_directory = Path.home()
        self._configure_style()
        self._build_header()
        self._build_tabs()
        self._build_statusbar()
        self.refresh_files()
        self.refresh_monitor()
        self.after(1000, self._clock_tick)
        self.after(2500, self._monitor_tick)

    def _configure_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", font=("DejaVu Sans", 10))
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=FG)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED)
        style.configure("Panel.TLabel", background=PANEL, foreground=FG)
        style.configure("Title.TLabel", background=BG, foreground=ACCENT,
                        font=("DejaVu Sans", 19, "bold"))
        style.configure("Heading.TLabel", background=PANEL, foreground=ACCENT,
                        font=("DejaVu Sans", 11, "bold"))
        style.configure("Value.TLabel", background=PANEL, foreground=FG,
                        font=("DejaVu Sans", 21, "bold"))
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL_ALT, foreground=FG,
                        padding=(18, 10), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "#171717")])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=FG, rowheight=27, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL_ALT,
                        foreground=ACCENT, relief="flat")
        style.map("Treeview", background=[("selected", "#40566a")],
                  foreground=[("selected", FG)])
        style.configure("TButton", background=PANEL_ALT, foreground=FG,
                        padding=(10, 7), borderwidth=0)
        style.map("TButton", background=[("active", ACCENT)],
                  foreground=[("active", "#171717")])
        style.configure("Accent.TButton", background=ACCENT, foreground="#171717",
                        padding=(12, 8), font=("DejaVu Sans", 10, "bold"))
        style.configure("TEntry", fieldbackground=PANEL_ALT, foreground=FG,
                        insertcolor=FG, borderwidth=0, padding=7)
        style.configure("TProgressbar", troughcolor=PANEL_ALT,
                        background=ACCENT, bordercolor=PANEL)

    def _build_header(self):
        header = tk.Frame(self, bg=BG, padx=22, pady=16)
        header.pack(fill="x")
        left = tk.Frame(header, bg=BG)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text=" Ultima", bg=BG, fg=ACCENT,
                 font=("DejaVu Sans", 21, "bold")).pack(anchor="w")
        tk.Label(left, text="SYSTEM CONSOLE",
                 bg=BG, fg=MUTED, font=("DejaVu Sans", 9)).pack(anchor="w")
        self.clock_label = tk.Label(header, text="", bg=BG, fg=FG,
                                    font=("DejaVu Sans Mono", 11))
        self.clock_label.pack(side="right", anchor="e")

    def _build_tabs(self):
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        self.dashboard_tab = ttk.Frame(self.tabs, padding=18)
        self.files_tab = ttk.Frame(self.tabs, padding=18)
        self.workshop_tab = ttk.Frame(self.tabs, padding=18)
        self.monitor_tab = ttk.Frame(self.tabs, padding=18)
        self.tools_tab = ttk.Frame(self.tabs, padding=18)
        self.settings_tab = ttk.Frame(self.tabs, padding=18)

        self.tabs.add(self.dashboard_tab, text="  Dashboard  ")
        self.tabs.add(self.files_tab, text="  Files  ")
        self.tabs.add(self.workshop_tab, text="  Workshop  ")
        self.tabs.add(self.monitor_tab, text="  Monitor  ")
        self.tabs.add(self.tools_tab, text="  Tools  ")
        self.tabs.add(self.settings_tab, text="  About  ")

        self._build_dashboard()
        self._build_files()
        self._build_workshop()
        self._build_monitor()
        self._build_tools()
        self._build_settings()

    def _panel(self, parent, title, value="—", subtitle=""):
        frame = ttk.Frame(parent, style="Panel.TFrame", padding=16)
        ttk.Label(frame, text=title.upper(), style="Heading.TLabel").pack(anchor="w")
        value_label = ttk.Label(frame, text=value, style="Value.TLabel")
        value_label.pack(anchor="w", pady=(10, 2))
        if subtitle:
            ttk.Label(frame, text=subtitle, style="Panel.TLabel").pack(anchor="w")
        return frame, value_label

    def _build_dashboard(self):
        ttk.Label(self.dashboard_tab, text="System overview",
                  font=("DejaVu Sans", 17, "bold")).pack(anchor="w")
        ttk.Label(self.dashboard_tab, text="A quick look at your Citrus environment.",
                  style="Muted.TLabel").pack(anchor="w", pady=(3, 18))

        cards = ttk.Frame(self.dashboard_tab)
        cards.pack(fill="x")
        self.cpu_card, self.cpu_value = self._panel(cards, "Processor", "—", "CPU utilisation")
        self.ram_card, self.ram_value = self._panel(cards, "Memory", "—", "RAM utilisation")
        self.disk_card, self.disk_value = self._panel(cards, "Storage", "—", "Root filesystem")
        for card in (self.cpu_card, self.ram_card, self.disk_card):
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        lower = ttk.Frame(self.dashboard_tab)
        lower.pack(fill="both", expand=True, pady=(18, 0))
        system = ttk.Frame(lower, style="Panel.TFrame", padding=16)
        system.pack(side="left", fill="both", expand=True, padx=(0, 10))
        ttk.Label(system, text="SYSTEM INFORMATION", style="Heading.TLabel").pack(anchor="w")
        self.system_info = tk.Text(system, height=9, bg=PANEL, fg=FG,
                                   insertbackground=FG, relief="flat",
                                   font=("DejaVu Sans Mono", 10), wrap="word")
        self.system_info.pack(fill="both", expand=True, pady=(12, 0))
        self.system_info.configure(state="disabled")

        quick = ttk.Frame(lower, style="Panel.TFrame", padding=16)
        quick.pack(side="left", fill="y")
        ttk.Label(quick, text="QUICK ACTIONS", style="Heading.TLabel").pack(anchor="w")
        ttk.Button(quick, text="Open file manager",
                   command=self.open_file_manager).pack(fill="x", pady=(14, 7))
        ttk.Button(quick, text="Open terminal",
                   command=self.open_terminal).pack(fill="x", pady=7)
        ttk.Button(quick, text="Refresh system",
                   command=self.refresh_monitor).pack(fill="x", pady=7)

    def _build_files(self):
        ttk.Label(self.files_tab, text="File browser",
                  font=("DejaVu Sans", 17, "bold")).pack(anchor="w")
        bar = ttk.Frame(self.files_tab)
        bar.pack(fill="x", pady=(14, 10))
        ttk.Button(bar, text="↑ Parent", command=self.go_parent).pack(side="left")
        ttk.Button(bar, text="Refresh", command=self.refresh_files).pack(side="left", padx=6)
        self.path_var = tk.StringVar(value=str(self.current_directory))
        ttk.Entry(bar, textvariable=self.path_var).pack(side="left", fill="x", expand=True, padx=8)
        ttk.Button(bar, text="Go", command=self.go_to_path).pack(side="left")

        columns = ("name", "kind", "size")
        self.file_tree = ttk.Treeview(self.files_tab, columns=columns,
                                      show="headings", selectmode="browse")
        self.file_tree.heading("name", text="Name")
        self.file_tree.heading("kind", text="Type")
        self.file_tree.heading("size", text="Size")
        self.file_tree.column("name", width=500, anchor="w")
        self.file_tree.column("kind", width=150, anchor="w")
        self.file_tree.column("size", width=120, anchor="e")
        self.file_tree.pack(fill="both", expand=True)
        self.file_tree.bind("<Double-1>", self.open_selected_file)
        ttk.Label(self.files_tab, text="Double-click a folder to open it.",
                  style="Muted.TLabel").pack(anchor="w", pady=(8, 0))

    def _build_workshop(self):
        ttk.Label(self.workshop_tab, text="Workshop",
                  font=("DejaVu Sans", 17, "bold")).pack(anchor="w")
        ttk.Label(self.workshop_tab,
                  text="Your projects and development workspace.",
                  style="Muted.TLabel").pack(anchor="w", pady=(3, 18))
        card = ttk.Frame(self.workshop_tab, style="Panel.TFrame", padding=18)
        card.pack(fill="x")
        ttk.Label(card, text="PROJECT WORKSPACE", style="Heading.TLabel").pack(anchor="w")
        self.project_path = tk.StringVar(value=str(Path.home() / "projects"))
        pathrow = ttk.Frame(card, style="Panel.TFrame")
        pathrow.pack(fill="x", pady=(14, 8))
        ttk.Entry(pathrow, textvariable=self.project_path).pack(side="left", fill="x", expand=True)
        ttk.Button(pathrow, text="Browse…", command=self.choose_project_folder).pack(side="left", padx=(8, 0))
        ttk.Button(card, text="Open workspace",
                   style="Accent.TButton", command=self.open_project_folder).pack(anchor="w", pady=(8, 0))

        info = ttk.Frame(self.workshop_tab, style="Panel.TFrame", padding=18)
        info.pack(fill="x", pady=14)
        ttk.Label(info, text="CITRUS DEVELOPMENT NOTE", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(info, text="Keep source code in your home directory and install stable "
                             "applications under /opt/citrus. This keeps development files "
                             "separate from the installed system.",
                  style="Panel.TLabel", wraplength=800, justify="left").pack(anchor="w", pady=(10, 0))

    def _build_monitor(self):
        ttk.Label(self.monitor_tab, text="Hardware monitor",
                  font=("DejaVu Sans", 17, "bold")).pack(anchor="w")
        ttk.Label(self.monitor_tab, text="Live readings where supported by this system.",
                  style="Muted.TLabel").pack(anchor="w", pady=(3, 18))
        self.monitor_rows = {}
        for key, label in (("cpu", "CPU usage"), ("memory", "Memory usage"),
                           ("disk", "Disk usage"), ("temperature", "CPU temperature")):
            row = ttk.Frame(self.monitor_tab, style="Panel.TFrame", padding=14)
            row.pack(fill="x", pady=5)
            ttk.Label(row, text=label, style="Panel.TLabel").pack(side="left")
            value = ttk.Label(row, text="—", style="Panel.TLabel",
                              font=("DejaVu Sans Mono", 11, "bold"))
            value.pack(side="right")
            self.monitor_rows[key] = value
        self.monitor_note = ttk.Label(self.monitor_tab, text="", style="Muted.TLabel")
        self.monitor_note.pack(anchor="w", pady=12)

    def _build_tools(self):
        ttk.Label(self.tools_tab, text="Tools",
                  font=("DejaVu Sans", 17, "bold")).pack(anchor="w")
        ttk.Label(self.tools_tab, text="Launch common system utilities.",
                  style="Muted.TLabel").pack(anchor="w", pady=(3, 18))
        actions = [
            ("Terminal", self.open_terminal),
            ("System file manager", self.open_file_manager),
            ("Python interpreter", lambda: self.launch_command(["python3"])),
            ("System information", self.show_system_info),
        ]
        for name, callback in actions:
            row = ttk.Frame(self.tools_tab, style="Panel.TFrame", padding=13)
            row.pack(fill="x", pady=5)
            ttk.Label(row, text=name, style="Panel.TLabel").pack(side="left")
            ttk.Button(row, text="Launch", command=callback).pack(side="right")

    def _build_settings(self):
        ttk.Label(self.settings_tab, text="Settings",
                  font=("DejaVu Sans", 17, "bold")).pack(anchor="w")
        ttk.Label(self.settings_tab, text="Application information and preferences.",
                  style="Muted.TLabel").pack(anchor="w", pady=(3, 18))
        panel = ttk.Frame(self.settings_tab, style="Panel.TFrame", padding=18)
        panel.pack(fill="x")
        ttk.Label(panel, text="ABOUT GUILLOTINE", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(panel, text=f"{APP_NAME}  •  Version {VERSION}\n"
                             "Made by me (Acceleron66)\n\n"
                             "This is for viewing stuff on your computer, a bit like the task manager. "
                             "You have to admit this is awesome.",
                  style="Panel.TLabel", justify="left").pack(anchor="w", pady=(12, 0))
        ttk.Button(self.settings_tab, text="Quit Ultima",
                   command=self.destroy).pack(anchor="w", pady=16)

    def _build_statusbar(self):
        bar = tk.Frame(self, bg="#0b0f13", padx=18, pady=7)
        bar.pack(fill="x", side="bottom")
        self.status_var = tk.StringVar(value="SYSTEM READY  •  ULTIMA")
        tk.Label(bar, textvariable=self.status_var, bg="#0b0f13", fg=GREEN,
                 font=("DejaVu Sans Mono", 9)).pack(side="left")
        tk.Label(bar, text=f"v{VERSION}", bg="#0b0f13", fg=MUTED,
                 font=("DejaVu Sans Mono", 9)).pack(side="right")

    def set_status(self, text):
        self.status_var.set(text)

    def _clock_tick(self):
        self.clock_label.config(text=time.strftime("%a %d %b %Y   %H:%M:%S"))
        self.after(1000, self._clock_tick)

    def _monitor_tick(self):
        self.refresh_monitor()
        self.after(3000, self._monitor_tick)

    def refresh_monitor(self):
        cpu = memory = disk = None
        if psutil:
            try:
                cpu = psutil.cpu_percent(interval=None)
                memory = psutil.virtual_memory().percent
                disk = psutil.disk_usage("/").percent
            except Exception:
                pass
        else:
            # Fallback for Linux systems without psutil.
            try:
                load = os.getloadavg()[0]
                cores = os.cpu_count() or 1
                cpu = min(100, load / cores * 100)
            except (AttributeError, OSError):
                pass
            try:
                usage = shutil.disk_usage("/")
                disk = usage.used / usage.total * 100
            except OSError:
                pass

        self.cpu_value.config(text=f"{cpu:.0f}%" if cpu is not None else "N/A")
        self.ram_value.config(text=f"{memory:.0f}%" if memory is not None else "N/A")
        self.disk_value.config(text=f"{disk:.0f}%" if disk is not None else "N/A")

        self.monitor_rows["cpu"].config(text=f"{cpu:.1f}%" if cpu is not None else "Unavailable")
        self.monitor_rows["memory"].config(text=f"{memory:.1f}%" if memory is not None else "Unavailable")
        self.monitor_rows["disk"].config(text=f"{disk:.1f}%" if disk is not None else "Unavailable")

        temperature = self.read_temperature()
        self.monitor_rows["temperature"].config(
            text=f"{temperature:.1f} °C" if temperature is not None else "Not exposed by system"
        )
        self.monitor_note.config(
            text=("Detailed CPU and memory readings use psutil." if psutil else
                  "Install psutil for more detailed CPU and memory readings.")
        )

        info = (
            f"Operating system : {platform.system()} {platform.release()}\n"
            f"Machine          : {platform.machine()}\n"
            f"Hostname         : {platform.node()}\n"
            f"Python           : {platform.python_version()}\n"
            f"Home directory   : {Path.home()}\n"
            f"CPU cores        : {os.cpu_count() or 'Unknown'}\n"
            f"Monitor library  : {'psutil' if psutil else 'built-in fallback'}"
        )
        self.system_info.configure(state="normal")
        self.system_info.delete("1.0", "end")
        self.system_info.insert("1.0", info)
        self.system_info.configure(state="disabled")

    @staticmethod
    def read_temperature():
        candidates = list(Path("/sys/class/thermal").glob("thermal_zone*/temp"))
        candidates += list(Path("/sys/class/hwmon").glob("hwmon*/temp*_input"))
        for path in candidates:
            try:
                raw = float(path.read_text().strip())
                value = raw / 1000 if raw > 1000 else raw
                if -20 <= value <= 150:
                    return value
            except (OSError, ValueError):
                continue
        return None

    def refresh_files(self):
        self.file_tree.delete(*self.file_tree.get_children())
        try:
            entries = sorted(self.current_directory.iterdir(),
                             key=lambda p: (not p.is_dir(), p.name.lower()))
            for entry in entries:
                try:
                    if entry.is_dir():
                        kind, size = "Directory", "—"
                    else:
                        kind = entry.suffix or "File"
                        size = self.format_size(entry.stat().st_size)
                    self.file_tree.insert("", "end", iid=str(entry),
                                          values=(entry.name, kind, size))
                except OSError:
                    continue
            self.path_var.set(str(self.current_directory))
            self.set_status(f"FILE BROWSER  •  {self.current_directory}")
        except (OSError, PermissionError) as exc:
            messagebox.showerror("Cannot open folder", str(exc))

    @staticmethod
    def format_size(size):
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if size < 1024 or unit == "TB":
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def go_parent(self):
        parent = self.current_directory.parent
        if parent != self.current_directory:
            self.current_directory = parent
            self.refresh_files()

    def go_to_path(self):
        path = Path(self.path_var.get()).expanduser()
        if path.is_dir():
            self.current_directory = path.resolve()
            self.refresh_files()
        else:
            messagebox.showwarning("Invalid directory", "That folder does not exist.")

    def open_selected_file(self, _event=None):
        selection = self.file_tree.selection()
        if not selection:
            return
        path = Path(selection[0])
        if path.is_dir():
            self.current_directory = path
            self.refresh_files()
        else:
            self.open_path(path)

    def open_path(self, path):
        try:
            if sys.platform.startswith("linux"):
                subprocess.Popen(["xdg-open", str(path)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            elif os.name == "nt":
                os.startfile(str(path))
            else:
                messagebox.showinfo("Selected file", str(path))
        except Exception as exc:
            messagebox.showerror("Could not open file", str(exc))

    def open_file_manager(self):
        self.open_path(self.current_directory)

    def open_terminal(self):
        candidates = (["x-terminal-emulator"], ["gnome-terminal"],
                      ["xfce4-terminal"], ["konsole"], ["xterm"])
        for command in candidates:
            if shutil.which(command[0]):
                try:
                    subprocess.Popen(command)
                    return
                except OSError:
                    pass
        messagebox.showinfo("Terminal", "No supported terminal emulator was found.")

    def launch_command(self, command):
        try:
            subprocess.Popen(command)
        except OSError as exc:
            messagebox.showerror("Launch failed", str(exc))

    def choose_project_folder(self):
        folder = filedialog.askdirectory(initialdir=self.project_path.get() or str(Path.home()))
        if folder:
            self.project_path.set(folder)

    def open_project_folder(self):
        path = Path(self.project_path.get()).expanduser()
        if not path.is_dir():
            messagebox.showwarning("Workspace not found",
                                   "Choose an existing project folder first.")
            return
        self.open_path(path)

    def show_system_info(self):
        self.tabs.select(self.dashboard_tab)
        self.set_status("SYSTEM INFORMATION DISPLAYED")


if __name__ == "__main__":
    app = GuillotineApp()
    app.mainloop()
