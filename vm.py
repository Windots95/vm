import tkinter as tk
from tkinter import simpledialog, messagebox, colorchooser
import random, datetime

machines = {}

# ========== VM MANAGER ==========
class VMManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python VM Manager")
        self.attributes("-fullscreen", True)
        self.configure(bg="white")

        toolbar = tk.Frame(self, bg="lightgray", height=40)
        toolbar.pack(fill="x", side="top")

        tk.Button(toolbar, text="New", command=self.new_vm).pack(side="left", padx=5, pady=5)
        tk.Button(toolbar, text="Settings", command=self.settings_vm).pack(side="left", padx=5, pady=5)
        tk.Button(toolbar, text="Discard", command=self.discard_vm).pack(side="left", padx=5, pady=5)
        tk.Button(toolbar, text="Start", command=self.start_vm).pack(side="left", padx=5, pady=5)

        self.machine_label = tk.Label(self, text="No VM Created", bg="white", font=("Arial", 20))
        self.machine_label.pack(expand=True)

    def new_vm(self):
        name = simpledialog.askstring("New VM", "Enter VM Name:")
        if not name: return
        ram = simpledialog.askinteger("RAM", "Enter RAM % (1-100):", minvalue=1, maxvalue=100)
        hdd = simpledialog.askinteger("Hard Disk", "Enter HDD size (GB):", minvalue=1, maxvalue=1024)
        machines[name] = {"ram": ram, "hdd": hdd, "user": None, "password": None}
        self.machine_label.config(text=f"VM Created: {name}")

    def settings_vm(self):
        if not machines: return messagebox.showwarning("No VM", "No machine")
        vm_name = list(machines.keys())[0]
        m = machines[vm_name]
        messagebox.showinfo("Settings", f"VM: {vm_name}\nRAM: {m['ram']}%\nHDD: {m['hdd']}GB")

    def discard_vm(self):
        if not machines: return messagebox.showwarning("No VM", "No machine")
        vm_name = list(machines.keys())[0]
        del machines[vm_name]
        self.machine_label.config(text="No VM Created")

    def start_vm(self):
        if not machines: return messagebox.showwarning("No VM", "No machine")
        vm_name = list(machines.keys())[0]
        self.destroy()
        VMBoot(vm_name).mainloop()

# ========== BOOT ==========
class VMBoot(tk.Tk):
    def __init__(self, vm_name):
        super().__init__()
        self.vm_name = vm_name
        self.attributes("-fullscreen", True)
        self.configure(bg="black")

        self.label = tk.Label(self, text="Booting...", fg="white", bg="black", font=("Arial", 30))
        self.label.pack(expand=True)
        self.after(2000, self.setup_screen)

    def setup_screen(self):
        self.label.config(text="Setup: Installing system...")
        self.after(2000, self.random_screen)

    def random_screen(self):
        self.label.config(text=random.choice(["Configuring...", "Finalizing setup...", "Almost ready..."]))
        self.after(2000, self.user_setup)

    def user_setup(self):
        for w in self.winfo_children(): w.destroy()
        tk.Label(self, text="Who is using this VM?", fg="white", bg="black", font=("Arial", 20)).pack(pady=20)
        self.username = tk.Entry(self)
        self.username.pack(pady=5)
        tk.Label(self, text="Password:", fg="white", bg="black").pack()
        self.password = tk.Entry(self, show="*")
        self.password.pack(pady=5)
        tk.Button(self, text="Finish Setup", command=self.finish).pack(pady=20)

    def finish(self):
        machines[self.vm_name]["user"] = self.username.get()
        machines[self.vm_name]["password"] = self.password.get()
        self.destroy()
        VMLogin(self.vm_name).mainloop()

# ========== LOGIN ==========
class VMLogin(tk.Tk):
    def __init__(self, vm_name):
        super().__init__()
        self.vm_name = vm_name
        self.attributes("-fullscreen", True)
        self.configure(bg="black")

        tk.Label(self, text=f"Login to {vm_name}", fg="white", bg="black", font=("Arial", 20)).pack(pady=20)
        self.user = tk.Entry(self); self.user.pack()
        self.pwd = tk.Entry(self, show="*"); self.pwd.pack()
        tk.Button(self, text="Login", command=self.login).pack(pady=20)

    def login(self):
        if self.user.get()==machines[self.vm_name]["user"] and self.pwd.get()==machines[self.vm_name]["password"]:
            self.destroy(); VMDesktop(self.vm_name).mainloop()
        else: messagebox.showerror("Login Failed","Invalid login")

# ========== DESKTOP ==========
class VMDesktop(tk.Tk):
    def __init__(self, vm_name):
        super().__init__()
        self.vm_name = vm_name
        self.attributes("-fullscreen", True)
        self.configure(bg="skyblue")

        # Right-click menu
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Change Wallpaper", command=self.change_wallpaper)
        self.menu.add_command(label="Change Color", command=self.change_color)
        self.menu.add_command(label="Change Display", command=self.change_display)
        self.menu.add_command(label="Shutdown", command=self.shutdown)
        self.bind("<Button-3>", self.show_menu)

        # Taskbar
        bar = tk.Frame(self, bg="gray", height=30); bar.pack(side="bottom", fill="x")
        self.clock = tk.Label(bar, text="", bg="gray", fg="white"); self.clock.pack(side="right", padx=10)
        self.update_clock()
        tk.Button(bar, text="Start", command=self.start_menu).pack(side="left")

        # Desktop icons
        tk.Button(self, text="Notepad", command=lambda: Notepad()).place(x=50,y=50)
        tk.Button(self, text="Calc", command=lambda: Calculator()).place(x=50,y=100)
        tk.Button(self, text="Paint", command=lambda: PaintApp()).place(x=50,y=150)
        tk.Button(self, text="WordPad", command=lambda: WordPad()).place(x=50,y=200)
        tk.Button(self, text="Winver", command=lambda: Winver()).place(x=50,y=250)
        tk.Button(self, text="Settings", command=lambda: VMSettings(self)).place(x=50,y=300)

    def update_clock(self):
        now = datetime.datetime.now().strftime("%H:%M:%S %d-%m-%Y")
        self.clock.config(text=now)
        self.after(1000,self.update_clock)

    def show_menu(self,e): self.menu.tk_popup(e.x_root,e.y_root)
    def change_wallpaper(self): self.configure(bg=random.choice(["skyblue","pink","lightgreen","beige"]))
    def change_color(self): self.configure(bg=colorchooser.askcolor()[1] or "skyblue")
    def change_display(self): self.geometry("800x600+100+100")
    def shutdown(self): self.destroy(); Shutdown().mainloop()
    def start_menu(self): messagebox.showinfo("Start Menu","Apps available: Notepad, Calc, Paint, WordPad, Winver, Settings")

# ========== APPS ==========
class Notepad(tk.Toplevel):
    def __init__(self):
        super().__init__(); self.title("Notepad"); self.geometry("400x300")
        tk.Text(self).pack(expand=True,fill="both")

class Calculator(tk.Toplevel):
    def __init__(self):
        super().__init__(); self.title("Calculator"); self.geometry("300x400")
        self.exp=""; self.e=tk.Entry(self,font=("Arial",20)); self.e.pack(fill="x")
        for i,b in enumerate(["7","8","9","+","4","5","6","-","1","2","3","*","0",".","=","/"]):
            tk.Button(self,text=b,width=5,height=2,command=lambda x=b:self.click(x)).grid(row=i//4+1,column=i%4)
    def click(self,ch):
        if ch=="=":
            try:self.exp=str(eval(self.exp))
            except:self.exp="Err"
        else:self.exp+=str(ch)
        self.e.delete(0,"end"); self.e.insert(0,self.exp)

class PaintApp(tk.Toplevel):
    def __init__(self):
        super().__init__(); self.title("Paint"); self.geometry("500x400")
        self.c=tk.Canvas(self,bg="white"); self.c.pack(fill="both",expand=True)
        self.c.bind("<B1-Motion>", self.paint)
    def paint(self,e): self.c.create_oval(e.x,e.y,e.x+4,e.y+4,fill="black")

class WordPad(tk.Toplevel):
    def __init__(self):
        super().__init__(); self.title("WordPad"); self.geometry("500x400")
        self.text=tk.Text(self,font=("Arial",12)); self.text.pack(expand=True,fill="both")

class Winver(tk.Toplevel):
    def __init__(self):
        super().__init__(); self.title("Winver"); self.geometry("300x150")
        tk.Label(self,text="Python VM OS\nVersion 1.0\n( Fake Windows )",font=("Arial",14)).pack(expand=True)

class VMSettings(tk.Toplevel):
    def __init__(self,parent):
        super().__init__(); self.title("Settings"); self.geometry("300x200")
        tk.Button(self,text="Change Wallpaper",command=parent.change_wallpaper).pack(pady=5)
        tk.Button(self,text="Change Color",command=parent.change_color).pack(pady=5)
        tk.Button(self,text="Change Display",command=parent.change_display).pack(pady=5)

# ========== SHUTDOWN ==========
class Shutdown(tk.Tk):
    def __init__(self):
        super().__init__(); self.attributes("-fullscreen",True); self.configure(bg="black")
        tk.Label(self,text="Shutting down...",fg="white",bg="black",font=("Arial",30)).pack(expand=True)
        self.after(3000,self.destroy)

# ========== RUN ==========
if __name__=="__main__":
    VMManager().mainloop()
