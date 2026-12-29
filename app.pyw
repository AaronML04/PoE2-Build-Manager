"""PoE II Build Manager — native desktop UI."""
import os, subprocess, sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from manager import Manager

BG="#14161A"; PANEL="#1D2026"; SIDE="#191B20"; GOLD="#E0B96E"; TEXT="#F2EEE6"; MUTED="#A4A6AF"; BORDER="#353840"; GREEN="#80C59B"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        if os.name == "nt":
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PoE2.BuildManager.Desktop")
            except (OSError, AttributeError):
                pass
        self.title("PoE II · Build Manager")
        icon_path = Path(__file__).resolve().with_name("app.ico")
        if icon_path.exists():
            try:
                self.iconbitmap(default=str(icon_path))
            except tk.TclError:
                pass
        self.geometry("990x650")
        self.minsize(850,550)
        self.configure(bg=BG)
        self.option_add("*Font",("Segoe UI",10))
        self.manager=Manager()
        self.group=None
        self.names=[]
        self.style=ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TScrollbar",background=PANEL,troughcolor=BG,bordercolor=PANEL,arrowcolor=MUTED)
        self.render()
        self.refresh_groups()
        self.select_group("Mercenario")
    def label(self,parent,text,size=10,color=TEXT,bg=BG,bold=False,**options):
        return tk.Label(parent,text=text,font=("Segoe UI",size,"bold" if bold else "normal"),fg=color,bg=bg,**options)
    def button(self,parent,text,command,primary=False):
        return tk.Button(parent,text=text,command=command,bg=GOLD if primary else PANEL,fg=BG if primary else TEXT,
                         activebackground="#F2D292" if primary else BORDER,activeforeground=BG if primary else TEXT,
                         relief="flat",bd=0,padx=13,pady=8,cursor="hand2",font=("Segoe UI",10,"bold" if primary else "normal"))
    def render(self):
        header=tk.Frame(self,bg=BG,padx=26,pady=20); header.pack(fill="x")
        title=tk.Frame(header,bg=BG);title.pack(side="left")
        self.label(title,"POE II",12,GOLD,bold=True).pack(anchor="w")
        self.label(title,"Build Manager",25,bold=True).pack(anchor="w")
        self.button(header,"Configuración",self.settings).pack(side="right",padx=(8,0))
        self.button(header,"Copia de seguridad",self.backup).pack(side="right")
        body=tk.Frame(self,bg=BG,padx=26);body.pack(fill="both",expand=True)
        side=tk.Frame(body,bg=SIDE,width=225,padx=12,pady=16);side.pack(side="left",fill="y");side.pack_propagate(False)
        self.label(side,"CATEGORÍAS",10,MUTED,SIDE,True).pack(anchor="w",padx=8,pady=(0,12))
        self.groups_frame=tk.Frame(side,bg=SIDE);self.groups_frame.pack(fill="both",expand=True)
        self.button(side,"+ Nueva categoría",self.add_group).pack(fill="x",pady=(10,0))
        main=tk.Frame(body,bg=PANEL,padx=22,pady=18);main.pack(side="left",fill="both",expand=True,padx=(12,0))
        bar=tk.Frame(main,bg=PANEL);bar.pack(fill="x")
        self.heading=self.label(bar,"",22,TEXT,PANEL,True);self.heading.pack(side="left")
        self.button(bar,"Importar builds",self.import_files,True).pack(side="right")
        self.count=self.label(main,"",10,MUTED,PANEL);self.count.pack(anchor="w",pady=(5,12))
        list_frame=tk.Frame(main,bg=PANEL);list_frame.pack(fill="both",expand=True)
        scrollbar=ttk.Scrollbar(list_frame,orient="vertical");scrollbar.pack(side="right",fill="y")
        self.listbox=tk.Listbox(list_frame,yscrollcommand=scrollbar.set,selectmode="extended",bg="#15171B",fg=TEXT,selectbackground="#58482D",selectforeground="#FFE0A0",
                                highlightthickness=1,highlightbackground=BORDER,highlightcolor=GOLD,relief="flat",font=("Segoe UI",12),activestyle="none",exportselection=False)
        self.listbox.pack(side="left",fill="both",expand=True)
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>",lambda e:self.activate(False))
        tools=tk.Frame(main,bg=PANEL);tools.pack(fill="x",pady=(10,12))
        self.button(tools,"Renombrar",self.rename).pack(side="left")
        self.button(tools,"Eliminar",self.remove).pack(side="left",padx=6)
        self.button(tools,"Abrir carpeta",self.open_library).pack(side="right")
        actions=tk.Frame(main,bg=PANEL);actions.pack(fill="x")
        self.button(actions,"Activar selección",lambda:self.activate(False),True).pack(side="left")
        self.button(actions,"Activar categoría",lambda:self.activate(True)).pack(side="left",padx=6)
        self.button(actions,"Desactivar",self.deactivate).pack(side="right")
        foot=tk.Frame(self,bg=BG,padx=26,pady=14);foot.pack(fill="x")
        self.status=self.label(foot,"",10,GREEN);self.status.pack(side="left")
        self.button(foot,"Abrir BuildPlanner",self.open_game).pack(side="right")
    def safely(self,fn):
        try: return fn()
        except Exception as e: messagebox.showerror("Build Manager",str(e),parent=self)
    def refresh_groups(self):
        for w in self.groups_frame.winfo_children():w.destroy()
        for group in self.manager.groups():
            active=group==self.group
            b=tk.Button(self.groups_frame,text=group,command=lambda g=group:self.select_group(g),anchor="w",padx=10,pady=6,
                        fg=GOLD if active else TEXT,bg="#3B3020" if active else SIDE,activebackground=BORDER,activeforeground=TEXT,bd=0,relief="flat",cursor="hand2")
            b.pack(fill="x",pady=1)
    def select_group(self,group):
        self.group=group;self.refresh_groups();self.refresh()
    def refresh(self):
        self.heading.config(text=self.group)
        self.names=[p.name for p in self.manager.builds(self.group)]
        self.listbox.delete(0,"end")
        for name in self.names:self.listbox.insert("end","  "+name)
        self.count.config(text=f"{len(self.names)} builds · Selecciona una o varias con Ctrl o Mayús" if self.names else "Sin builds. Importa un archivo .build o ZIP para empezar.")
        self.status.config(text=f"●  {self.manager.active_count()} builds gestionadas activas")
    def selected(self):
        return [self.names[i] for i in self.listbox.curselection()]
    def add_group(self):
        name=simpledialog.askstring("Nueva categoría","Nombre de la clase o personaje:",parent=self)
        if name:
            def action():
                self.manager.add_group(name.strip());self.select_group(name.strip())
            self.safely(action)
    def import_files(self):
        files=filedialog.askopenfilenames(parent=self,title="Importar builds",filetypes=[("Builds y ZIP","*.build *.zip"),("Todos","*.*")])
        if files:
            def action():
                try: paths=self.manager.import_files(self.group,files)
                finally:self.refresh()
                messagebox.showinfo("Importación",f"{len(paths)} archivos importados.",parent=self)
            self.safely(action)
    def ensure_game(self):
        if not self.manager.game.is_dir():
            messagebox.showwarning("Carpeta no encontrada","Selecciona la carpeta BuildPlanner en Configuración.",parent=self)
            self.settings()
        return self.manager.game.is_dir()
    def activate(self,all_group):
        names=self.names if all_group else self.selected()
        if not names: return messagebox.showinfo("Activar","Selecciona al menos una build.",parent=self)
        if not self.ensure_game():return
        def action():
            preserved=self.manager.activate(self.group,names)
            self.refresh()
            msg=f"{len(names)} builds activadas. Abre el árbol de pasivas (P) y elige tu guía."
            if preserved:msg+="\n\nSe han conservado archivos modificados: "+", ".join(preserved)
            messagebox.showinfo("Activación",msg,parent=self)
        self.safely(action)
    def deactivate(self):
        def action():
            preserved=self.manager.deactivate();self.refresh()
            if preserved:messagebox.showinfo("Archivos conservados","No se han eliminado estos archivos modificados: "+", ".join(preserved),parent=self)
        self.safely(action)
    def rename(self):
        names=self.selected()
        if len(names)!=1:return messagebox.showinfo("Renombrar","Selecciona una sola build.",parent=self)
        new=simpledialog.askstring("Renombrar","Nuevo nombre:",initialvalue=Path(names[0]).stem,parent=self)
        if new:
            self.safely(lambda:(self.manager.rename(self.group,names[0],new),self.refresh()))
    def remove(self):
        names=self.selected()
        if not names:return
        if messagebox.askyesno("Eliminar",f"¿Mover {len(names)} builds a la papelera de la aplicación? Las copias activas no se modifican hasta desactivar.",parent=self):
            self.safely(lambda:([self.manager.remove(self.group,n) for n in names],self.refresh()))
    def settings(self):
        path=filedialog.askdirectory(parent=self,title="Selecciona BuildPlanner",initialdir=str(self.manager.game if self.manager.game.exists() else Path.home()))
        if path:
            def action():
                self.manager.set_game(path);self.refresh()
            self.safely(action)
    def backup(self):
        from datetime import date
        dest=filedialog.asksaveasfilename(parent=self,defaultextension=".zip",initialfile=f"PoE2-builds-{date.today()}.zip",filetypes=[("ZIP","*.zip")])
        if dest:
            self.safely(lambda:(self.manager.backup(dest),messagebox.showinfo("Copia","Copia guardada correctamente.",parent=self)))
    def open_path(self,path):
        if os.name=="nt":os.startfile(str(path))
        else:subprocess.Popen(["xdg-open",str(path)])
    def open_library(self):self.safely(lambda:self.open_path(self.manager.group_path(self.group)))
    def open_game(self):
        if self.ensure_game():self.safely(lambda:self.open_path(self.manager.game))

if __name__=="__main__":
    App().mainloop()
