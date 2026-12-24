"""Windows 试玩发布窗口。仅提交本次选择的文件。"""
import json, queue, shutil, subprocess, sys, tempfile, threading, webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD

BASE = Path(__file__).resolve().parent
URL = 'https://ah-lt.github.io/playable-gallery/'
rows = json.loads((BASE/'list.js').read_text(encoding='utf8').removeprefix('const games='))
groups = {t:sorted({r[3] for r in rows if r[2]==t} | {'其他'}) for t in ('3D','2D')}
items = {}
events = queue.Queue()
busy = False

# 优先识别原目录或已发布文件名，否则使用界面选项
def classify(path):
    for parent in path.parents:
        if parent.name in ('2D项目','3D项目'):
            t = parent.name[:2]
            return t, path.parent.name if path.parent.name in groups[t] else '其他'
    matches = [(t,c) for _,name,t,c in rows if name==path.stem]
    return matches[0] if len(matches)==1 else (kind.get(),category.get())

# 将拖入或选中的文件加入列表，显示实际提交分类
def add(paths):
    if busy:
        return
    invalid = []
    for raw in paths:
        path = Path(raw).resolve()
        if path.suffix.lower() != '.html' or not path.is_file():
            invalid.append(path.name)
        elif path not in items.values():
            t,c = classify(path)
            key = table.insert('', 'end', values=(path.name,t,c))
            items[key] = path
    status.set(f'待提交 {len(items)} 个文件')
    if invalid:
        messagebox.showwarning('仅支持单文件 HTML','已跳过：'+'、'.join(invalid))

# 解析资源管理器拖入的多个路径，保留空格
def drop(event):
    add(root.tk.splitlist(event.data))
    return 'copy'

# 按维度刷新玩法列表并更新选中行
def change(event):
    if event.widget == kind:
        category.configure(values=groups[kind.get()])
        category.set('其他')
    for key in table.selection():
        table.item(key,values=(items[key].name,kind.get(),category.get()))

# 将选中案例的分类同步到编辑框
def select(event):
    if table.selection():
        _,t,c = table.item(table.selection()[0],'values')
        kind.set(t)
        category.configure(values=groups[t])
        category.set(c)

# 仅从提交队列中移除选中的文件
def remove():
    for key in table.selection():
        table.delete(key)
        del items[key]
    status.set(f'待提交 {len(items)} 个文件')

# 在临时目录中整理文件并运行原有发布程序
def publish(batch, dry=False):
    try:
        with tempfile.TemporaryDirectory() as folder:
            for path,t,c in batch:
                target = Path(folder)/(t+'项目')/c/path.name
                target.parent.mkdir(parents=True,exist_ok=True)
                if target.exists():
                    raise ValueError('同分类存在重名文件：'+path.name)
                shutil.copy2(path,target)
            cmd = [str(Path(sys.executable).with_name('python.exe')),'-X','utf8','-B','-u',
                   str(BASE/'update_gallery.py'),'--source',folder]
            if dry:
                cmd.append('--dry-run')
            with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                    encoding='utf8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW) as proc:
                for line in proc.stdout:
                    events.put(('log',line.strip()))
                code = proc.wait()
        events.put(('error' if code else 'done',''))
    except Exception as exc:
        events.put(('error',str(exc)))

# 提交当前队列，后台处理避免窗口卡顿
def submit():
    global busy
    if not items:
        status.set('请先拖入 HTML 文件')
        return
    busy = True
    for widget in controls:
        widget.configure(state='disabled')
    log.configure(state='normal')
    log.delete('1.0','end')
    log.configure(state='disabled')
    status.set('正在处理，请勿关闭窗口…')
    batch = [(path,*table.item(key,'values')[1:]) for key,path in items.items()]
    threading.Thread(target=publish,args=(batch,)).start()

# 在界面线程显示发布进度及结果
def poll():
    global busy
    while not events.empty():
        action,text = events.get()
        if text:
            log.configure(state='normal')
            log.insert('end',text+'\n')
            log.see('end')
            log.configure(state='disabled')
        if action!='log':
            busy = False
            for widget in controls:
                widget.configure(state='readonly' if widget in (kind,category) else 'normal')
            if action=='done':
                table.delete(*items)
                items.clear()
                status.set('处理完成，可打开网页查看')
            else:
                status.set('未完成，请查看上方日志')
    root.after(120,poll)

# 发布过程中保留窗口，防止意外中断
def close():
    if busy:
        status.set('仍在提交，请等处理结束后再关闭')
    else:
        root.destroy()

root = TkinterDnD.Tk()
root.title('试玩案例发布 · AH-LT')
root.geometry('720x610')
root.minsize(620,540)
root.configure(bg='#f3f6fb')
root.option_add('*Font','{Microsoft YaHei UI} 10')
root.protocol('WM_DELETE_WINDOW',close)
box = tk.Frame(root,bg='#f3f6fb')
box.pack(fill='both',expand=True,padx=24,pady=18)
tk.Label(box,text='发布试玩案例',font=('Microsoft YaHei UI',17,'bold'),bg='#f3f6fb',fg='#152744').pack(anchor='w')
banner = tk.Label(box,text='拖入一个或多个 HTML 文件，或点击这里选择',bg='#e3edff',fg='#184ec4',
                  cursor='hand2',pady=22,highlightthickness=1,highlightbackground='#97b6ed')
banner.pack(fill='x',pady=12)
banner.bind('<Button-1>',lambda e:add(filedialog.askopenfilenames(filetypes=[('HTML','*.html')])) if not busy else None)
bar = ttk.Frame(box)
bar.pack(fill='x',pady=(0,8))
ttk.Label(bar,text='分类').pack(side='left')
kind = ttk.Combobox(bar,values=list(groups),width=5,state='readonly')
kind.set('3D')
category = ttk.Combobox(bar,values=groups['3D'],width=12,state='readonly')
category.set('其他')
for combo in (kind,category):
    combo.pack(side='left',padx=5)
    combo.bind('<<ComboboxSelected>>',change)
ttk.Label(bar,text='选中行后可批量修改').pack(side='left')
delete = ttk.Button(bar,text='移除选中',command=remove)
delete.pack(side='right')
panel = ttk.Frame(box)
panel.pack(fill='both',expand=True)
table = ttk.Treeview(panel,columns=('文件名','类型','玩法'),show='headings',height=6)
for name,width in zip(table['columns'],(360,70,125)):
    table.heading(name,text=name)
    table.column(name,width=width)
scroll = ttk.Scrollbar(panel,command=table.yview)
scroll.pack(side='right',fill='y')
table.configure(yscrollcommand=scroll.set)
table.pack(fill='both',expand=True)
table.bind('<<TreeviewSelect>>',select)
for widget in (root,banner,table):
    widget.drop_target_register(DND_FILES)
    widget.dnd_bind('<<Drop>>',drop)
tk.Label(box,text='只公开发布列表中的文件。同分类同名会更新原案例，重复内容自动跳过。',bg='#f3f6fb',fg='#52617b').pack(anchor='w',pady=8)
log = tk.Text(box,height=5,bg='#18263d',fg='#e2ebfb',padx=9,pady=6,state='disabled',relief='flat')
log.pack(fill='x')
footer = tk.Frame(box,bg='#f3f6fb')
footer.pack(fill='x',pady=(12,0))
status = tk.StringVar(value='等待添加文件')
tk.Label(footer,textvariable=status,bg='#f3f6fb',fg='#234376').pack(side='left')
button = tk.Button(footer,text='提交发布',bg='#215bd9',fg='white',relief='flat',padx=24,pady=7,command=submit)
button.pack(side='right')
ttk.Button(footer,text='打开网页',command=lambda:webbrowser.open(URL)).pack(side='right',padx=12)
controls = (button,kind,category,delete)
if __name__=='__main__':
    poll()
    root.mainloop()
