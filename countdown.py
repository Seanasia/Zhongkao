"""只用 Python 标准库的中考、二诊倒计时。"""

from datetime import date
from pathlib import Path
import re
import sqlite3
import sys
import tkinter as tk
from tkinter import messagebox, ttk


EXAMS = ("中考", "二诊")


def database_path():
    # 单文件 exe 的 __file__ 指向临时解包目录；数据库必须放在 exe 旁。
    program = sys.executable if getattr(sys, "frozen", False) else __file__
    return Path(program).resolve().parent / "countdown.sqlite3"


def parse_date(value):
    value = value.strip()
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("日期格式为 YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValueError("日期无效，请检查月份和天数") from error


def days_remaining(target, today):
    return max(0, (target - today).days)


class SettingsStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(str(self.path))
        try:
            with self.connection:
                self.connection.execute(
                    "CREATE TABLE IF NOT EXISTS exams (name TEXT PRIMARY KEY, exam_date TEXT)"
                )
                # 仅迁移旧版用户亲自保存的日期，旧版示例日期不再使用。
                old_table = self.connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'settings'"
                ).fetchone()
                if old_table:
                    self.connection.execute(
                        "INSERT OR IGNORE INTO exams (name, exam_date) "
                        "SELECT '中考', substr(exam_time, 1, 10) FROM settings "
                        "WHERE id = 1 AND configured = 1"
                    )
                self.connection.executemany(
                    "INSERT OR IGNORE INTO exams (name, exam_date) VALUES (?, NULL)",
                    ((name,) for name in EXAMS),
                )
        except Exception:
            self.connection.close()
            raise

    def load(self):
        rows = dict(self.connection.execute("SELECT name, exam_date FROM exams"))
        return {name: parse_date(rows[name]) if rows.get(name) else None for name in EXAMS}

    def save(self, dates):
        # 两个日期在同一事务内保存，空值表示未设置。
        with self.connection:
            self.connection.executemany(
                "INSERT INTO exams (name, exam_date) VALUES (?, ?) "
                "ON CONFLICT(name) DO UPDATE SET exam_date = excluded.exam_date",
                ((name, dates[name].isoformat() if dates[name] else None) for name in EXAMS),
            )

    def close(self):
        self.connection.close()


class CountdownApp:
    def __init__(self, root, store):
        self.root = root
        self.store = store
        self.store.load()
        self.timer = None
        self.dialog = None
        root.title("倒计时")
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.labels = {}
        for name in EXAMS:
            text = tk.StringVar()
            self.labels[name] = text
            tk.Label(root, textvariable=text).pack(anchor="w")
        self.menu = tk.Menu(root, tearoff=False)
        self.menu.add_command(label="修改日期", command=self.edit_dates)
        root.bind("<Button-3>", self.show_menu)
        if sys.platform == "darwin":
            root.bind("<Button-2>", self.show_menu)
            root.bind("<Control-Button-1>", self.show_menu)
        root.bind("<Control-e>", lambda event: self.edit_dates())
        self.tick()

    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def refresh(self):
        dates = self.store.load()
        today = date.today()
        for name in EXAMS:
            days = days_remaining(dates[name], today) if dates[name] else "--"
            self.labels[name].set(f"距离{name}还有 {days} 天")

    def tick(self):
        try:
            self.refresh()
        except (sqlite3.Error, ValueError):
            for name in EXAMS:
                self.labels[name].set(f"距离{name}还有 -- 天")
        self.timer = self.root.after(1000, self.tick)

    def edit_dates(self):
        if self.dialog is not None and self.dialog.winfo_exists():
            self.dialog.lift()
            return
        try:
            dates = self.store.load()
        except (sqlite3.Error, ValueError) as error:
            messagebox.showerror("读取失败", str(error), parent=self.root)
            return
        dialog = self.dialog = tk.Toplevel(self.root)
        dialog.title("修改日期")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        panel = ttk.Frame(dialog)
        panel.pack()
        fields = {}
        for row, name in enumerate(EXAMS):
            ttk.Label(panel, text=name).grid(row=row, column=0, sticky="w")
            fields[name] = tk.StringVar(value=dates[name].isoformat() if dates[name] else "")
            ttk.Entry(panel, textvariable=fields[name], width=22).grid(row=row, column=1)
        ttk.Label(panel, text="YYYY-MM-DD，留空为未设置").grid(row=2, columnspan=2)

        def save():
            try:
                new_dates = {name: parse_date(fields[name].get()) if fields[name].get().strip()
                             else None for name in EXAMS}
                self.store.save(new_dates)
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("保存失败", str(error), parent=dialog)
                return
            self.refresh()
            dialog.destroy()

        ttk.Button(panel, text="保存", command=save).grid(row=3, columnspan=2)
        dialog.bind("<Return>", lambda event: save())
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        dialog.grab_set()

    def close(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        self.store.close()
        self.root.destroy()


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    root.withdraw()
    store = None
    try:
        store = SettingsStore(database_path())
        CountdownApp(root, store)
    except (sqlite3.Error, OSError, ValueError) as error:
        messagebox.showerror("启动失败", str(error), parent=root)
        if store is not None:
            store.close()
        root.destroy()
        return
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
