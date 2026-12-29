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
        self.title("PoE II · Build Manager 1.1.1")
        icon_path = Path(__file__).resolve().with_name("app.ico")
        if icon_path.exists():
            try:
                self.iconbitmap(default=str(icon_path))
            except tk.TclError:
                pass
        self.geometry("1120x700")
        self.minsize(1000,620)
        self.configure(bg=BG)
        self.option_add("*Font",("Segoe UI",10))
        self.manager=Manager()
        self.group=None
        self.names=[]
        self.group_controls=[]
        self.style=ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TScrollbar",background=PANEL,troughcolor=BG,bordercolor=PANEL,arrowcolor=MUTED)
        self.style.configure("Treeview",background=SIDE,fieldbackground=SIDE,foreground=TEXT,rowheight=29,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Treeview",background=[("selected","#3B3020")],foreground=[("selected",GOLD)])
        self.render()
        groups=self.manager.groups()
        self.select_group(groups[0] if groups else None)
    def label(self,parent,text,size=10,color=TEXT,bg=BG,bold=False,**options):
        return tk.Label(parent,text=text,font=("Segoe UI",size,"bold" if bold else "normal"),fg=color,bg=bg,**options)
    def button(self,parent,text,command,primary=False):
        return tk.Button(parent,text=text,command=command,bg=GOLD if primary else PANEL,fg=BG if primary else TEXT,
                         activebackground="#F2D292" if primary else BORDER,activeforeground=BG if primary else TEXT,
                         relief="flat",bd=0,padx=13,pady=8,cursor="hand2",font=("Segoe UI",10,"bold" if primary else "normal"))
    def group_button(self,parent,text,command,primary=False):
        button=self.button(parent,text,command,primary)
        button.config(disabledforeground="#676B76")
        self.group_controls.append(button)
        return button
    def render(self):
        header=tk.Frame(self,bg=BG,padx=26,pady=20); header.pack(fill="x")
        title=tk.Frame(header,bg=BG);title.pack(side="left")
        self.label(title,"POE II  ·  V1.1.1",12,GOLD,bold=True).pack(anchor="w")
        self.label(title,"Build Manager",25,bold=True).pack(anchor="w")
        self.button(header,"Configuración",self.settings).pack(side="right",padx=(8,0))
        self.button(header,"Copia de seguridad",self.backup).pack(side="right")
        body=tk.Frame(self,bg=BG,padx=26);body.pack(fill="both",expand=True)
        side=tk.Frame(body,bg=SIDE,width=260,padx=12,pady=16);side.pack(side="left",fill="y");side.pack_propagate(False)
        self.label(side,"BUILDS",10,MUTED,SIDE,True).pack(anchor="w",padx=8,pady=(0,12))
        tree_frame=tk.Frame(side,bg=SIDE);tree_frame.pack(fill="both",expand=True)
        tree_scroll=ttk.Scrollbar(tree_frame,orient="vertical");tree_scroll.pack(side="right",fill="y")
        self.tree=ttk.Treeview(tree_frame,show="tree",selectmode="browse",yscrollcommand=tree_scroll.set)
        self.tree.pack(side="left",fill="both",expand=True);tree_scroll.config(command=self.tree.yview)
        self.tree.bind("<<TreeviewSelect>>",self.on_tree_select)
        self.tree_example=self.label(tree_frame,"Ejemplo de nombre:\nMercenario de granadas",10,"#777B84",SIDE,justify="left",anchor="w")
        self.button(side,"+ Crear build",self.add_group,True).pack(fill="x",pady=(8,0))
        row=tk.Frame(side,bg=SIDE);row.pack(fill="x",pady=(5,0))
        self.group_button(row,"Renombrar",self.rename_group).pack(side="left",fill="x",expand=True)
        self.group_button(row,"Eliminar",self.remove_group).pack(side="right",fill="x",expand=True)
        main=tk.Frame(body,bg=PANEL,padx=22,pady=18);main.pack(side="left",fill="both",expand=True,padx=(12,0))
        bar=tk.Frame(main,bg=PANEL);bar.pack(fill="x")
        self.heading=self.label(bar,"",20,TEXT,PANEL,True,anchor="w",wraplength=390,justify="left");self.heading.pack(side="left",fill="x",expand=True)
        self.group_button(bar,"Importar archivos",self.import_files,True).pack(side="right")
        self.group_button(bar,"Importar existentes",self.import_existing).pack(side="right",padx=(0,6))
        self.count=self.label(main,"",10,MUTED,PANEL);self.count.pack(anchor="w",pady=(5,12))
        list_frame=tk.Frame(main,bg=PANEL);list_frame.pack(fill="both",expand=True)
        scrollbar=ttk.Scrollbar(list_frame,orient="vertical");scrollbar.pack(side="right",fill="y")
        self.listbox=tk.Listbox(list_frame,yscrollcommand=scrollbar.set,selectmode="extended",bg="#15171B",fg=TEXT,selectbackground="#58482D",selectforeground="#FFE0A0",
                                highlightthickness=1,highlightbackground=BORDER,highlightcolor=GOLD,relief="flat",font=("Segoe UI",12),activestyle="none",exportselection=False)
        self.listbox.pack(side="left",fill="both",expand=True)
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>",lambda e:self.activate(False))
        self.empty_hint=self.label(list_frame,"",12,"#777B84","#15171B",justify="center")
        tools=tk.Frame(main,bg=PANEL);tools.pack(fill="x",pady=(10,12))
        self.group_button(tools,"Renombrar",self.rename).pack(side="left")
        self.group_button(tools,"Eliminar",self.remove).pack(side="left",padx=6)
        self.group_button(tools,"Mover a…",self.move_selected).pack(side="left")
        self.group_button(tools,"Duplicados",self.show_duplicates).pack(side="left",padx=6)
        self.group_button(tools,"Abrir carpeta",self.open_library).pack(side="right")
        actions=tk.Frame(main,bg=PANEL);actions.pack(fill="x")
        self.group_button(actions,"Activar selección",lambda:self.activate(False),True).pack(side="left")
        self.group_button(actions,"Activar build",lambda:self.activate(True)).pack(side="left",padx=6)
        self.button(actions,"Desactivar",self.deactivate).pack(side="right")
        foot=tk.Frame(self,bg=BG,padx=26,pady=14);foot.pack(fill="x")
        self.status=self.label(foot,"",10,GREEN);self.status.pack(side="left")
        self.button(foot,"Actualizar",lambda:self.safely(self.refresh)).pack(side="left",padx=10)
        self.button(foot,"Abrir BuildPlanner",self.open_game).pack(side="right")
    def safely(self,fn):
        try: return fn()
        except Exception as e: messagebox.showerror("Build Manager",str(e),parent=self)
    def refresh_groups(self):
        opened={item for item in self.manager.groups() if self.tree.exists(item) and self.tree.item(item,"open")}
        nodes=self.tree.get_children()
        if nodes:self.tree.delete(*nodes)
        for group in self.manager.groups():
            parent,_,name=group.rpartition("/")
            self.tree.insert(parent,"end",iid=group,text=name,open=group in opened or not parent)
        if self.group and self.tree.exists(self.group):
            self.tree.selection_set(self.group);self.tree.see(self.group)
        if self.manager.groups():
            self.tree_example.place_forget()
        else:
            self.tree_example.place(x=13,y=16)
    def on_tree_select(self,event=None):
        items=self.tree.selection()
        if items and items[0]!=self.group:
            self.group=items[0];self.safely(self.refresh)
    def select_group(self,group):
        self.group=group;self.refresh_groups();self.refresh()
    def refresh(self):
        groups=self.manager.groups()
        if self.group not in groups:
            self.group=groups[0] if groups else None
            self.refresh_groups()
        for button in self.group_controls:
            button.config(state="normal" if self.group else "disabled")
        self.listbox.delete(0,"end")
        self.empty_hint.place_forget()
        if self.group is None:
            self.names=[]
            self.heading.config(text="Tu biblioteca de builds")
            self.count.config(text="Crea tu primera build para importar sus archivos.")
            self.empty_hint.config(text="Tu biblioteca está vacía\n\nEjemplo: Mercenario de granadas")
            self.empty_hint.place(relx=.5,rely=.5,anchor="center")
        else:
            self.heading.config(text=self.group.replace("/","  /  "))
            self.names=[p.name for p in self.manager.builds(self.group)]
            statuses=self.manager.active_statuses(self.group)
            for idx,name in enumerate(self.names):
                status=statuses[name]
                prefix="● ACTIVA  " if status=="activa" else "◆ EXTERNA  " if status=="externa" else "   "
                self.listbox.insert("end",prefix+name)
                if status:self.listbox.itemconfig(idx,foreground=GREEN if status=="activa" else GOLD)
            self.count.config(text=f"{len(self.names)} archivos · Ctrl o Mayús para seleccionar varios" if self.names else "Sin archivos. Importa un .build o ZIP.")
            if not self.names:
                self.empty_hint.config(text="Importa los archivos .build de tu guía\nEjemplo: Acto 1.build, Endgame.build")
                self.empty_hint.place(relx=.5,rely=.5,anchor="center")
        self.status.config(text=f"● {self.manager.active_count()} gestionadas activas  ·  {len(self.manager.existing_builds())} externas en el juego")
    def selected(self):
        return [self.names[i] for i in self.listbox.curselection()]
    def add_group(self):
        name=simpledialog.askstring("Crear build","Nombre de tu build:\nEjemplo: Mercenario de granadas",parent=self)
        if name:
            self.safely(lambda:self.select_group(self.manager.add_group(name.strip())))
    def rename_group(self):
        name=simpledialog.askstring("Renombrar build","Nuevo nombre:",initialvalue=self.group.rsplit("/",1)[-1],parent=self)
        if name:self.safely(lambda:self.select_group(self.manager.rename_group(self.group,name)))
    def remove_group(self):
        if not messagebox.askyesno("Eliminar build",f"¿Mover '{self.group}' y todos sus archivos y subcarpetas a la papelera de la aplicación? Las copias activas se conservan hasta desactivar.",parent=self):return
        def action():
            self.manager.remove_group(self.group)
            groups=self.manager.groups()
            self.select_group(groups[0] if groups else None)
        self.safely(action)
    def move_selected(self):
        names=self.selected()
        if not names:return messagebox.showinfo("Mover builds","Selecciona al menos una build.",parent=self)
        targets=[g for g in self.manager.groups() if g!=self.group]
        if not targets:return messagebox.showinfo("Mover builds","Crea otra build primero.",parent=self)
        dialog=tk.Toplevel(self);dialog.title("Mover builds");dialog.configure(bg=PANEL);dialog.geometry("420x390");dialog.transient(self);dialog.grab_set()
        self.label(dialog,"Selecciona la carpeta de destino",12,TEXT,PANEL,True).pack(anchor="w",padx=15,pady=12)
        items=tk.Listbox(dialog,bg=BG,fg=TEXT,selectbackground="#58482D",exportselection=False)
        items.pack(fill="both",expand=True,padx=15)
        for group in targets:items.insert("end",group)
        def move():
            if not items.curselection():return
            target=targets[items.curselection()[0]]
            def action():
                moved=[];errors=[]
                for name in names:
                    try:self.manager.move_build(self.group,name,target);moved.append(name)
                    except (ValueError,OSError) as exc:errors.append(f"{name}: {exc}")
                dialog.destroy();self.refresh()
                messagebox.showinfo("Mover builds",f"{len(moved)} movidas."+("\n"+"\n".join(errors) if errors else ""),parent=self)
            self.safely(action)
        self.button(dialog,"Mover",move,True).pack(pady=12)
    def show_duplicates(self):
        names=self.selected()
        if len(names)!=1:return messagebox.showinfo("Duplicados","Selecciona una sola build.",parent=self)
        def action():
            same=self.manager.library_duplicates(self.group,names[0])
            messagebox.showinfo("Duplicados","Se encontraron copias idénticas:\n"+"\n".join(f"{g} / {n}" for g,n in same) if same else "No hay otra copia idéntica en la biblioteca.",parent=self)
        self.safely(action)
    def import_files(self):
        if self.group is None:return
        files=filedialog.askopenfilenames(parent=self,title="Importar builds",filetypes=[("Builds y ZIP","*.build *.zip"),("Todos","*.*")])
        if files:
            def action():
                try: paths=self.manager.import_files(self.group,files)
                finally:self.refresh()
                messagebox.showinfo("Importación",f"{len(paths)} archivos importados.\n{len(self.manager.last_duplicates)} duplicados omitidos en esta build.",parent=self)
            self.safely(action)
    def import_existing(self):
        if self.group is None:return
        if not self.ensure_game():return
        def action():
            paths=self.manager.existing_builds()
            if not paths:return messagebox.showinfo("Importar existentes","No hay archivos externos en BuildPlanner.",parent=self)
            dialog=tk.Toplevel(self);dialog.title("Importar builds existentes");dialog.configure(bg=PANEL);dialog.geometry("650x470");dialog.transient(self);dialog.grab_set()
            self.label(dialog,"Builds externas detectadas",17,GOLD,PANEL,True).pack(anchor="w",padx=18,pady=(15,5))
            self.label(dialog,f"Destino: {self.group}",10,MUTED,PANEL).pack(anchor="w",padx=18,pady=(0,10))
            frame=tk.Frame(dialog,bg=PANEL);frame.pack(fill="both",expand=True,padx=18)
            scroll=ttk.Scrollbar(frame,orient="vertical");scroll.pack(side="right",fill="y")
            items=tk.Listbox(frame,bg=BG,fg=TEXT,selectmode="extended",selectbackground="#58482D",exportselection=False,yscrollcommand=scroll.set);items.pack(fill="both",expand=True);scroll.config(command=items.yview)
            for path in paths:items.insert("end",path.name)
            items.selection_set(0,"end")
            archive=tk.BooleanVar(value=False)
            check=tk.Checkbutton(dialog,text="Retirar originales del juego después de guardar un respaldo",variable=archive,bg=PANEL,fg=TEXT,selectcolor=SIDE,activebackground=PANEL,activeforeground=TEXT,anchor="w")
            check.pack(fill="x",padx=18,pady=(10,2))
            self.label(dialog,"Si no marcas esta opción, los originales se conservan en BuildPlanner.",10,MUTED,PANEL).pack(anchor="w",padx=18)
            def do_import():
                names=[paths[i].name for i in items.curselection()]
                if not names:return
                if archive.get() and not messagebox.askyesno("Confirmar respaldo",f"¿Guardar copias de {len(names)} archivos en la biblioteca y en Respaldo BuildPlanner, y retirarlos del juego? Solo se retirarán si se verifica el contenido.",parent=dialog):return
                def run():
                    try: imported,archived,folder=self.manager.import_existing(self.group,names,archive.get())
                    finally:self.refresh()
                    dialog.destroy()
                    messagebox.showinfo("Importación",f"{len(imported)} nuevas, {len(self.manager.last_duplicates)} idénticas omitidas, {len(archived)} originales respaldados."+ (f"\nRespaldo: {folder}" if folder else ""),parent=self)
                self.safely(run)
            self.button(dialog,"Importar selección",do_import,True).pack(pady=14)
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
            msg=f"{len(names)-len(self.manager.last_activation_skipped)} copias nuevas activadas. Abre el árbol de pasivas (P) y elige tu guía."
            if self.manager.last_activation_skipped:msg+="\n\nNo se han duplicado: "+", ".join(self.manager.last_activation_skipped)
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
