"""Editor de tradução de Shadowrun para Windows e Python."""
import json
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

from projeto import Project, LABELS, BASE, ROOT, norm, text, title, atomic

NAVY='#10283a'
TEAL='#046358'
INK='#192f44'
PAPER='#f3f6f9'
MUTED='#485d70'
ERROR='#a33420'

class Editor(tk.Tk):
    def __init__(self, root=ROOT):
        super().__init__()
        self.withdraw()
        self.p=Project(root)
        self.current=None
        self.rendering=False
        self.geometry('1140x775')
        self.minsize(870,615)
        self.configure(bg=PAPER)
        self.option_add('*Font',('Segoe UI',10))
        self.search=tk.StringVar()
        self.category=tk.StringVar(value='Todas')
        self.filter=tk.StringVar(value='Tudo')
        self.count=tk.StringVar()
        self.rom_status=tk.StringVar()
        self.caption=tk.StringVar()
        self.info=tk.StringVar()
        self.notice=tk.StringVar()
        self.ref_label=tk.StringVar()
        self.menu_bar()
        self.layout()
        self.search.trace_add('write',lambda *_: self.refresh())
        self.category.trace_add('write',lambda *_: self.refresh())
        self.filter.trace_add('write',lambda *_: self.refresh())
        self.bind('<Control-f>',self.find)
        self.bind('<Control-s>',lambda e:self.save())
        self.bind('<F5>',lambda e:self.validate_all())
        self.bind('<Control-Return>',lambda e:self.generate())
        self.protocol('WM_DELETE_WINDOW',self.close)
        self.refresh()
        if '--autoteste' not in sys.argv:self.deiconify()

    def menu_bar(self):
        bar=tk.Menu(self)
        self.configure(menu=bar)
        def menu(name,rows):
            m=tk.Menu(bar,tearoff=False)
            bar.add_cascade(label=name,menu=m)
            for row in rows:
                if not row:
                    m.add_separator()
                else:
                    m.add_command(label=row[0],command=row[1],accelerator=row[2] if len(row)>2 else '')
        menu('Arquivo',[('Selecionar ROM original…',self.choose_rom),
              ('Importar tradução JSON…',self.import_file),('Salvar revisão',self.save,'Ctrl+S'),
              ('Exportar cópia JSON…',self.export),None,('Abrir pasta de edições',self.open_folder),
              ('Sair',self.close)])
        menu('Editar',[('Localizar',self.find,'Ctrl+F'),('Desfazer no campo',lambda:self.edit.event_generate('<<Undo>>')),
              ('Refazer no campo',lambda:self.edit.event_generate('<<Redo>>')),
              ('Reverter para a última gravação',lambda:self.revert(False)),
              ('Restaurar texto publicado',lambda:self.revert(True))])
        menu('Tradução',[('Validar textos',self.validate_all,'F5'),('Gerar ROM e patch IPS',self.generate,'Ctrl+Enter')])
        menu('Ajuda',[('Como editar e testar',self.help)])

    def layout(self):
        style=ttk.Style(self)
        style.theme_use('clam')
        style.configure('.',font=('Segoe UI',10))
        style.configure('Treeview',rowheight=27,background='white',fieldbackground='white',foreground=INK,borderwidth=0)
        style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),foreground=NAVY,background='#e1e9f0',padding=5)
        style.map('Treeview',background=[('selected','#c8e7e3')],foreground=[('selected','#083d3c')])
        style.configure('TButton',padding=(10,6),background='#e3ebf2',borderwidth=0,foreground=NAVY)
        style.map('TButton',background=[('active','#d3e0ef')])
        style.configure('Primary.TButton',background=TEAL,foreground='white',font=('Segoe UI',10,'bold'))
        style.map('Primary.TButton',background=[('active','#0e7067')])
        head=tk.Frame(self,bg=NAVY,padx=16,pady=10)
        head.pack(fill='x')
        tk.Label(head,text='Shadowrun',font=('Segoe UI',17,'bold'),fg='white',bg=NAVY).pack(side='left')
        tk.Label(head,text='Editor de tradução   /   PT-BR',bg=NAVY,fg='#b5d9df').pack(side='left',padx=16)
        for name,command,style in [('Gerar ROM + IPS',self.generate,'Primary.TButton'),('Salvar',self.save,'TButton'),('Validar',self.validate_all,'TButton')]:
            ttk.Button(head,text=name,command=command,style=style).pack(side='right',padx=3)
        row=tk.Frame(self,bg=PAPER)
        row.pack(fill='x',padx=16,pady=(12,7))
        tk.Label(row,text='Buscar',bg=PAPER,fg=INK).pack(side='left')
        self.query=ttk.Entry(row,textvariable=self.search,width=18)
        self.query.pack(side='left',fill='x',expand=True,padx=(6,12),ipady=3)
        for label,var,values in [('Categoria',self.category,['Todas',*LABELS.values()]),
                                 ('Exibir',self.filter,['Tudo','Modificados','Não salvos','Com avisos','Com moldura'])]:
            tk.Label(row,text=label,bg=PAPER,fg=INK).pack(side='left')
            ttk.Combobox(row,textvariable=var,values=values,state='readonly',width=17).pack(side='left',padx=(6,12),ipady=2)
        ttk.Button(row,text='Limpar',command=self.clear).pack(side='left')
        bottom=tk.Frame(self,bg='#e0e9f0',padx=14,pady=5)
        bottom.pack(side='bottom',fill='x')
        tk.Label(bottom,textvariable=self.count,bg='#e0e9f0',fg=INK).pack(side='left')
        ttk.Button(bottom,text='Escolher ROM…',command=self.choose_rom).pack(side='right')
        tk.Label(bottom,textvariable=self.rom_status,fg=TEAL,bg='#e0e9f0').pack(side='right',padx=12)
        pane=ttk.Panedwindow(self,orient='vertical')
        pane.pack(fill='both',expand=True,padx=16,pady=(4,10))
        listing=tk.Frame(pane,bg='white')
        pane.add(listing,weight=5)
        self.tree=ttk.Treeview(listing,columns=('group','original','pt','state'),show='headings',height=8,selectmode='browse')
        for col,heading,width in zip(self.tree['columns'],['Categoria e posição','Inglês na ROM','Texto em português','Situação'],[181,280,345,117]):
            self.tree.heading(col,text=heading,anchor='w')
            self.tree.column(col,width=width,minwidth=80,stretch=col in ('original','pt'))
        scroll=ttk.Scrollbar(listing,command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y')
        self.tree.pack(fill='both',expand=True)
        self.tree.tag_configure('stripe',background='#f5f8fb')
        self.tree.tag_configure('changed',foreground=TEAL)
        self.tree.tag_configure('error',foreground=ERROR,background='#ffefe8')
        self.tree.tag_configure('locked',foreground='#657788')
        self.tree.bind('<<TreeviewSelect>>',self.select)
        detail=tk.Frame(pane,bg='white',padx=14,pady=9)
        pane.add(detail,weight=2)
        detail.grid_columnconfigure((0,1),weight=1,uniform='half')
        detail.grid_rowconfigure(2,weight=1)
        def label(variable,col,row,**kw):
            w=tk.Label(detail,textvariable=variable,bg='white',**kw)
            w.grid(row=row,column=col,sticky='w',padx=4,pady=2)
            return w
        label(self.caption,0,0,font=('Segoe UI',12,'bold'),fg=NAVY)
        label(self.info,1,0,fg=TEAL)
        label(self.ref_label,0,1,fg=MUTED)
        tk.Label(detail,text='Português brasileiro',bg='white',fg=MUTED).grid(row=1,column=1,sticky='w',padx=4)
        def box(col,editable):
            frame=tk.Frame(detail,bg='white')
            frame.grid(row=2,column=col,sticky='nsew',padx=4,pady=3)
            field=tk.Text(frame,width=12,height=5,wrap='word',undo=editable,font=('Segoe UI',11),
                        bg='white' if editable else PAPER,fg=INK,relief='flat',highlightthickness=1,
                        highlightbackground='#cad6df',highlightcolor=TEAL,padx=10,pady=6)
            scroll=ttk.Scrollbar(frame,command=field.yview)
            field.configure(yscrollcommand=scroll.set)
            scroll.pack(side='right',fill='y')
            field.pack(fill='both',expand=True)
            return field
        self.ref=box(0,False)
        self.edit=box(1,True)
        self.edit.bind('<<Modified>>',self.changed)
        self.message=tk.Label(detail,textvariable=self.notice,bg='white',fg=MUTED,anchor='w',justify='left',wraplength=590)
        self.message.grid(row=3,column=0,columnspan=2,sticky='w',padx=4,pady=(7,2))
        self.restore=ttk.Button(detail,text='Restaurar texto publicado',command=lambda:self.revert(True))
        self.restore.grid(row=3,column=1,sticky='e',padx=4,pady=(6,0))

    def key(self):
        return self.p.keys[self.current] if self.current is not None else None

    def sync(self):
        if not self.rendering and self.key() and self.edit['state']=='normal':
            self.p.set(self.key(),self.edit.get('1.0','end-1c'))

    def status(self):
        p=self.p
        pending=sum(text(p.tr,k)!=text(p.saved,k) for k in p.keys)
        self.title(('* ' if pending else '')+'Shadowrun • Editor de tradução')
        self.count.set(f'{len(self.tree.get_children())} de {len(p.keys)} entradas    ·    {pending} não salvas')
        self.rom_status.set('ROM original verificada' if p.rom else 'Sem ROM • revisão em português')

    def row(self,n):
        p=self.p
        key=p.keys[n]
        s=text(p.tr,key)
        state,tag='Publicado',''
        if p.problem(key): state,tag='Revisar','error'
        elif text(p.saved,key)!=s: state,tag='Não salvo','changed'
        elif text(p.base,key)!=s: state,tag='Modificado','changed'
        elif '[' in s or '{' in s: state,tag='Moldura','locked'
        en=p.en.get(key,'—')
        return (title(key),en.replace('\n',' / '),s.replace('\n',' / '),state),tag

    def refresh(self,force=False):
        self.sync()
        term=norm(self.search.get().strip())
        f=self.filter.get()
        self.tree.delete(*self.tree.get_children())
        chosen=None
        for n,key in enumerate(self.p.keys):
            if self.category.get() not in ('Todas',LABELS[key[0]]): continue
            values,tag=self.row(n)
            if term and term not in norm(' '.join(values[:3])): continue
            if f=='Modificados' and text(self.p.tr,key)==text(self.p.base,key): continue
            if f=='Não salvos' and text(self.p.tr,key)==text(self.p.saved,key): continue
            if f=='Com avisos' and tag!='error': continue
            if f=='Com moldura' and not any(c in text(self.p.base,key) for c in '[{'): continue
            self.tree.insert('','end',iid=str(n),values=values,tags=(tag,'stripe' if n%2 else 'plain'))
            if chosen is None or n==self.current: chosen=n
        if chosen is not None:
            self.tree.selection_set(str(chosen))
            self.tree.see(str(chosen))
        if chosen!=self.current or force or chosen is None: self.display(chosen)
        self.status()

    def select(self,event=None):
        sel=self.tree.selection()
        if sel and self.current!=int(sel[0]):
            self.sync()
            self.display(int(sel[0]))

    def display(self,index):
        self.current=index
        key=self.key()
        self.rendering=True
        try:
            self.caption.set(title(key) if key else 'Nenhum resultado')
            en=self.p.en.get(key)
            self.ref_label.set('Inglês da ROM' if en is not None else 'Tradução publicada')
            old=text(self.p.base,key) if key else ''
            for box,value in [(self.ref,en if en is not None else old),
                              (self.edit,text(self.p.tr,key) if key else '')]:
                box.configure(state='normal')
                box.delete('1.0','end')
                box.insert('1.0',value)
                box.edit_reset()
                box.edit_modified(False)
                if box==self.ref or not old.strip(): box.configure(state='disabled')
            self.restore.configure(state='normal' if old.strip() else 'disabled')
        finally:
            self.rendering=False
        self.hints()

    def hints(self):
        key=self.key()
        self.info.set(self.p.info(key) if key else '')
        error=self.p.problem(key) if key else ''
        self.message.configure(fg=ERROR if error else MUTED)
        if error: hint=error
        elif not key: hint='Ajuste a busca ou limpe os filtros.'
        elif not text(self.p.base,key).strip(): hint='Espaço reservado pelo jogo. Edição bloqueada.'
        elif key[0]=='pistas': hint='Caderno do jogo. Use até 24 caracteres por linha.'
        elif '$' in text(self.p.base,key): hint='Preserve os valores e os espaços usados para mostrar os preços.'
        elif '[' in text(self.p.base,key): hint='Não altere a linha de moldura. Preserve os espaços reservados.'
        else: hint='Troque de linha sem perder a edição. Ctrl+S salva todas as alterações.'
        self.notice.set(hint)

    def changed(self,event=None):
        if self.rendering or not self.edit.edit_modified(): return
        self.edit.edit_modified(False)
        self.sync()
        if self.key() and self.tree.exists(str(self.current)):
            values,tag=self.row(self.current)
            self.tree.item(str(self.current),values=values,tags=(tag,))
        self.hints()
        self.status()

    def clear(self):
        self.search.set('')
        self.category.set('Todas')
        self.filter.set('Tudo')

    def find(self,event=None):
        self.query.focus_set()
        self.query.selection_range(0,'end')
        return 'break'

    def revert(self,base):
        if not self.key() or self.edit['state']=='disabled': return
        value=text(self.p.base if base else self.p.saved,self.key())
        self.edit.edit_separator()
        self.edit.replace('1.0','end-1c',value)
        self.edit.edit_separator()
        self.changed()

    def error(self,exc):
        messagebox.showerror('Shadowrun • Editor',str(exc),parent=self)

    def choose_rom(self):
        name=filedialog.askopenfilename(title='Selecione a ROM original USA',parent=self,
             filetypes=[('Mega Drive','*.md *.bin *.gen'),('Todos','*.*')])
        if not name: return False
        try:
            self.p.open_rom(Path(name))
            self.refresh(True)
            return True
        except Exception as e:
            self.error(e)
            return False

    def save(self):
        self.sync()
        try:
            self.p.save()
            self.refresh()
            n=len(self.p.issues())
            self.notice.set(f'Revisão salva em Edicoes/pt-BR.json. Entradas com aviso: {n}.')
            return True
        except Exception as e:
            self.error(e)
            return False

    def confirm(self):
        self.sync()
        if self.p.tr==self.p.saved: return True
        choice=messagebox.askyesnocancel('Revisão não salva','Salvar as alterações antes de continuar?',parent=self)
        return choice is False or (choice is True and self.save())

    def import_file(self):
        name=filedialog.askopenfilename(title='Importar uma revisão',filetypes=[('Tradução','*.json')],parent=self)
        if not name or not self.confirm(): return
        try:
            self.p.import_json(Path(name))
            self.current=None
            self.clear()
            self.refresh(True)
        except Exception as e: self.error(e)

    def export(self):
        self.sync()
        name=filedialog.asksaveasfilename(title='Exportar revisão',defaultextension='.json',
               filetypes=[('Tradução','*.json')],initialfile='Shadowrun-revisao.json',parent=self)
        if not name: return
        path=Path(name).resolve()
        try:
            if path.suffix.lower()!='.json' or path.parent in (BASE.resolve().parent,(ROOT/'Textos').resolve()) or path in (self.p.file.resolve(),(self.p.folder/'pt-BR.anterior.json').resolve()):
                raise ValueError("Escolha um novo nome de arquivo JSON para a cópia.")
            atomic(path,(json.dumps(self.p.tr,indent=2,ensure_ascii=False)+'\n').encode('utf-8'))
            self.notice.set('Cópia exportada em '+path.name)
        except Exception as e: self.error(e)

    def ready(self):
        self.sync()
        if self.p.issues():
            self.clear()
            self.filter.set('Com avisos')
            self.error('Corrija as entradas com aviso antes de gerar o jogo. Você pode salvar o rascunho.')
            return False
        return self.p.rom is not None or self.choose_rom()

    def validate_all(self):
        if not self.ready(): return
        try:
            self.p.verify()
            messagebox.showinfo('Validação concluída','Compilação em memória concluída. Os textos cabem na ROM.',parent=self)
        except Exception as e: self.error(e)

    def generate(self):
        if not self.ready(): return
        try:
            if any(f.exists() for f in self.p.outputs()) and not messagebox.askyesno('Gerar nova edição',
                'Substituir a ROM e o patch gerados anteriormente na pasta Edicoes?',parent=self): return
            rom,patch=self.p.generate()
            self.refresh()
            messagebox.showinfo('Edição salva',f'Abra a ROM no emulador.\n{rom}\n\nPara compartilhar, use apenas o patch.\n{patch}',parent=self)
        except Exception as e: self.error(e)

    def open_folder(self):
        try:
            self.p.folder.mkdir(exist_ok=True)
            if sys.platform=='win32': os.startfile(self.p.folder)
            else: messagebox.showinfo('Pasta de edições',str(self.p.folder),parent=self)
        except Exception as e: self.error(e)

    def close(self):
        if self.confirm(): self.destroy()

    def help(self):
        messagebox.showinfo('Como editar',
            '1. Busque por texto, categoria ou endereço. A busca ignora acentos.\n\n'
            '2. Edite à direita. A coluna esquerda mostra a tradução publicada ou, com a ROM original, o inglês disponível. '
            'Preserve sinais, molduras, preços e quebras de linha.\n\n'
            '3. Use Ctrl+S para salvar na pasta Edicoes. A versão anterior fica em pt-BR.anterior.json.\n\n'
            '4. Escolha a ROM original USA, CRC32 FBB92909. Pressione F5 para validar e Ctrl+Enter para gerar a sua versão.\n\n'
            '5. Para sugerir uma correção, compartilhe o JSON exportado ou o IPS. Guarde as ROMs no seu computador.',parent=self)

if __name__=='__main__':
    try:
        app=Editor()
        if '--autoteste' in sys.argv:
            app.withdraw()
            app.update_idletasks()
            assert len(app.tree.get_children())==len(app.p.keys)
            assert app.p.rom and app.p.verify()
            app.destroy()
        else:
            app.mainloop()
    except Exception as exc:
        if '--autoteste' in sys.argv: raise
        messagebox.showerror('Falha ao abrir o editor',
           f'{exc}\n\nSe o rascunho estiver corrompido, renomeie Edicoes/pt-BR.json e tente outra vez.')
        sys.exit(1)
