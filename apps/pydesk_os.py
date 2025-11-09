import tkinter as tk
from tkinter import scrolledtext, messagebox
import time

# ==========================================================
#  APP WINDOW
# ==========================================================
class AppWindow(tk.Toplevel):
    def __init__(self, os_ref, title, builder):
        super().__init__()
        self.os_ref = os_ref
        self.app_title = title
        self.builder = builder
        self.is_min = False
        self.is_max = False
        self.protocol("WM_DELETE_WINDOW", self.close_window)

        self.overrideredirect(True)
        self.geometry("520x360+200+150")
        self.configure(bg="#202020")

        # ---- title bar ----
        bar = tk.Frame(self, bg="#323232", height=32)
        bar.pack(fill="x")
        bar.bind("<Button-1>", self.start_move)
        bar.bind("<B1-Motion>", self.on_move)

        tk.Label(bar, text=title, fg="white", bg="#323232",
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=10)

        btns = tk.Frame(bar, bg="#323232")
        btns.pack(side="right")
        tk.Button(btns, text="—", command=self.toggle_min, width=3,
                  bg="#323232", fg="white", relief="flat").pack(side="left")
        tk.Button(btns, text="⬜", command=self.toggle_max, width=3,
                  bg="#323232", fg="white", relief="flat").pack(side="left")
        tk.Button(btns, text="✕", command=self.close_window, width=3,
                  bg="#323232", fg="white", relief="flat").pack(side="left")

        # ---- content ----
        body = tk.Frame(self, bg="#f0f0f0")
        body.pack(expand=True, fill="both")
        builder(body)

    def start_move(self, e):
        self.x = e.x
        self.y = e.y

    def on_move(self, e):
        dx, dy = e.x - self.x, e.y - self.y
        x = self.winfo_x() + dx
        y = self.winfo_y() + dy
        self.geometry(f"+{x}+{y}")

    def close_window(self):
        self.os_ref.unregister(self)
        self.destroy()

    def toggle_min(self):
        if not self.is_min:
            self.withdraw()
            self.is_min = True
        else:
            self.deiconify()
            self.is_min = False
        self.os_ref.refresh_taskbar()

    def toggle_max(self):
        if not self.is_max:
            self.old_geo = self.geometry()
            self.geometry(f"{self.os_ref.root.winfo_width()}x{self.os_ref.root.winfo_height()-48}+0+0")
            self.is_max = True
        else:
            self.geometry(self.old_geo)
            self.is_max = False


# ==========================================================
#  APP BUILDERS
# ==========================================================
def notepad(frame):
    scrolledtext.ScrolledText(frame, wrap="word",
                              font=("Consolas", 11)).pack(expand=True, fill="both")

def terminal(frame):
    out = scrolledtext.ScrolledText(frame, bg="black", fg="lime",
                                    insertbackground="white")
    out.pack(expand=True, fill="both")
    entry = tk.Entry(frame, bg="black", fg="white", insertbackground="white")
    entry.pack(fill="x")
    def run(e=None):
        cmd = entry.get()
        out.insert("end", f"> {{cmd}}\n")
        if cmd == "help":
            out.insert("end", "Commands: help, echo, exit\n")
        elif cmd.startswith("echo "):
            out.insert("end", cmd[5:] + "\n")
        elif cmd == "exit":
            frame.master.destroy()
        else:
            out.insert("end", "Unknown command\n")
        entry.delete(0, "end")
    entry.bind("<Return>", run)


def browser(frame):
    tk.Label(frame, text="🌐 Simple Browser Mock",
             font=("Segoe UI", 12), bg="#f0f0f0").pack(expand=True)

def about():
    messagebox.showinfo("About PyDesk OS v1.0.4",
                        "PyDesk OS v1.0.4 – Windows 11 Style\nMade by @milink2929 on TikTok")


# ==========================================================
#  MAIN OS
# ==========================================================
class PyDeskOS:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PyDesk OS v1.0.4 – Windows 11 Style")
        self.root.geometry("1100x650")
        self.root.configure(bg="#d0d7df")

        self.apps = [
            ("📝 Notepad", notepad),
            ("💻 Terminal", terminal),
            ("🌐 Browser", browser),
            ("ℹ️ About", lambda f=None: about())
        ]
        self.open = {}

        # ---- wallpaper ----
        wall = tk.Canvas(self.root, bg="#cbd6e3", highlightthickness=0)
        wall.pack(fill="both", expand=True)
        for i in range(650):
            shade = 210 - i // 6
            wall.create_line(0, i, 1100, i, fill=f"#{{shade:02x}}{{shade:02x}}{{shade+15:02x}}")

        # ---- desktop icons ----
        desktop = tk.Frame(self.root, padx=40, pady=60, bg="")
        desktop.place(x=40, y=60)
        for i, (n, f) in enumerate(self.apps):
            tk.Button(desktop, text=n, width=15, height=2,
                      bg="#f3f3f3", fg="#202020", relief="flat",
                      font=("Segoe UI", 10),
                      command=lambda nm=n, fn=f: self.launch(nm, fn)).grid(row=i, column=0, pady=10)

        # ---- taskbar ----
        self.taskbar = tk.Frame(self.root, bg="#1f1f1f", height=48)
        self.taskbar.pack(side="bottom", fill="x")

        self.start_btn = tk.Button(self.taskbar, text="⊞", bg="#2d2d2d",
                                   fg="white", font=("Segoe UI", 12),
                                   relief="flat", width=3,
                                   command=self.show_start)
        self.start_btn.pack(side="left", padx=12, pady=5)

        self.center = tk.Frame(self.taskbar, bg="#1f1f1f")
        self.center.place(relx=0.5, rely=0.5, anchor="center")

        self.clock = tk.Label(self.taskbar, fg="white", bg="#1f1f1f",
                              font=("Segoe UI", 10))
        self.clock.pack(side="right", padx=15)
        self.update_clock()

    # ---- app management ----
    def launch(self, name, fn):
        win = AppWindow(self, name, fn)
        self.open[win] = name
        self.refresh_taskbar()

    def unregister(self, win):
        if win in self.open:
            del self.open[win]
        self.refresh_taskbar()

    def refresh_taskbar(self):
        for c in self.center.winfo_children():
            c.destroy()
        for w, n in self.open.items():
            label = f"[{{n}}]" if w.is_min else n
            tk.Button(self.center, text=label, bg="#2d2d2d", fg="white",
                      relief="flat", width=12, font=("Segoe UI", 9),
                      command=lambda win=w: self.toggle(win)).pack(side="left", padx=6, pady=5)

    def toggle(self, win):
        if win.is_min:
            win.toggle_min()
        else:
            win.lift()
            win.focus_force()

    # ---- start menu ----
    def show_start(self):
        menu = tk.Toplevel(self.root)
        menu.overrideredirect(True)
        menu.configure(bg="#2d2d2d")

        ww, wh = self.root.winfo_width(), self.root.winfo_height()
        mw, mh = int(ww * 0.42), int(wh * 0.55)
        menu.geometry(f"{{mw}}x{{mh}}+{{(ww//2)-(mw//2)}}+{{wh-mh-70}}")

        tk.Label(menu, text="Pinned Apps", fg="white", bg="#2d2d2d",
                 font=("Segoe UI", 12, "bold")).pack(pady=10)

        grid = tk.Frame(menu, bg="#2d2d2d")
        grid.pack(expand=True)
        for i, (n, f) in enumerate(self.apps):
            tk.Button(grid, text=n, bg="#404040", fg="white",
                      font=("Segoe UI", 10), width=20, relief="flat",
                      command=lambda nm=n, fn=f, m=menu:
                      (self.launch(nm, fn), m.destroy())
                      ).grid(row=i//2, column=i%2, padx=12, pady=10)

        tk.Button(menu, text="⏻ Shutdown", bg="#8b0000", fg="white",
                  width=20, relief="flat", font=("Segoe UI", 10),
                  command=self.root.destroy).pack(pady=15)

        menu.focus_set()
        menu.bind("<FocusOut>", lambda e: menu.destroy())

    # ---- clock ----
    def update_clock(self):
        self.clock.config(text=time.strftime("%H:%M"))
        self.root.after(60000, self.update_clock)

    def run(self):
        self.root.mainloop()


# ==========================================================
#  RUN
# ==========================================================
if __name__ == "__main__":
    PyDeskOS().run()