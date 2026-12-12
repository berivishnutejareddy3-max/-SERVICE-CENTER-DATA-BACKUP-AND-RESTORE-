"""
S22 BACKUP - Service Centre Data Backup and Restore
Medium-level Python mini project
Technology: Python, Tkinter, SQLite, shutil
Run: python main.py
"""

import os
import shutil
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "service_centre.db")
BACKUP_DIR = os.path.join(APP_DIR, "backups")


def connect_db():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    with connect_db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS service_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                device TEXT NOT NULL,
                issue TEXT NOT NULL,
                service_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending'
            )
        """)


class S22BackupApp:
    def __init__(self, root):
        self.root = root
        self.root.title("S22 Backup - Service Centre Management")
        self.root.geometry("1050x650")
        self.root.minsize(900, 560)
        initialize_database()
        self.build_ui()
        self.load_records()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#183153", height=75)
        header.pack(fill="x")
        tk.Label(header, text="S22 BACKUP", font=("Arial", 22, "bold"),
                 fg="white", bg="#183153").pack(pady=(10, 0))
        tk.Label(header, text="Service Centre Data Backup and Restore",
                 font=("Arial", 10), fg="#dce6f2", bg="#183153").pack()

        body = tk.Frame(self.root, padx=14, pady=12)
        body.pack(fill="both", expand=True)

        form = ttk.LabelFrame(body, text="Service Record Details", padding=12)
        form.pack(side="left", fill="y", padx=(0, 12))

        self.entries = {}
        fields = [
            ("Customer Name", "customer_name"),
            ("Phone Number", "phone"),
            ("Device / Model", "device"),
            ("Problem / Issue", "issue"),
        ]
        for row, (label, key) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=row*2, column=0, sticky="w", pady=(5, 2))
            ent = ttk.Entry(form, width=29)
            ent.grid(row=row*2+1, column=0, sticky="ew", pady=(0, 5))
            self.entries[key] = ent

        ttk.Label(form, text="Service Date (YYYY-MM-DD)").grid(row=8, column=0, sticky="w", pady=(5, 2))
        self.date_entry = ttk.Entry(form, width=29)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=9, column=0, sticky="ew", pady=(0, 5))

        ttk.Label(form, text="Status").grid(row=10, column=0, sticky="w", pady=(5, 2))
        self.status_var = tk.StringVar(value="Pending")
        ttk.Combobox(form, textvariable=self.status_var,
                     values=["Pending", "In Progress", "Completed"],
                     state="readonly", width=26).grid(row=11, column=0, sticky="ew", pady=(0, 10))

        ttk.Button(form, text="Add Service Record", command=self.add_record).grid(row=12, column=0, sticky="ew", pady=4)
        ttk.Button(form, text="Update Selected", command=self.update_record).grid(row=13, column=0, sticky="ew", pady=4)
        ttk.Button(form, text="Delete Selected", command=self.delete_record).grid(row=14, column=0, sticky="ew", pady=4)
        ttk.Button(form, text="Clear Form", command=self.clear_form).grid(row=15, column=0, sticky="ew", pady=4)

        right = tk.Frame(body)
        right.pack(side="left", fill="both", expand=True)

        tools = ttk.LabelFrame(right, text="Backup and Restore", padding=10)
        tools.pack(fill="x", pady=(0, 10))
        ttk.Button(tools, text="Create Backup", command=self.create_backup).pack(side="left", padx=5)
        ttk.Button(tools, text="Restore Backup", command=self.restore_backup).pack(side="left", padx=5)
        ttk.Button(tools, text="Refresh Records", command=self.load_records).pack(side="left", padx=5)
        self.info_label = ttk.Label(tools, text="Database ready")
        self.info_label.pack(side="right", padx=5)

        records_frame = ttk.LabelFrame(right, text="Service Centre Records", padding=8)
        records_frame.pack(fill="both", expand=True)
        columns = ("id", "customer", "phone", "device", "issue", "date", "status")
        self.tree = ttk.Treeview(records_frame, columns=columns, show="headings", height=15)
        headings = {
            "id": "ID", "customer": "Customer", "phone": "Phone",
            "device": "Device", "issue": "Issue", "date": "Date", "status": "Status"
        }
        widths = {"id": 45, "customer": 120, "phone": 95, "device": 105,
                  "issue": 150, "date": 90, "status": 90}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")
        yscroll = ttk.Scrollbar(records_frame, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(records_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        records_frame.rowconfigure(0, weight=1)
        records_frame.columnconfigure(0, weight=1)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        footer = tk.Label(self.root, text="S22 Backup | Keep a separate copy of important service data",
                          bg="#eaf0f6", fg="#183153", pady=7)
        footer.pack(fill="x")

    def get_form_data(self):
        data = {key: entry.get().strip() for key, entry in self.entries.items()}
        data["service_date"] = self.date_entry.get().strip()
        data["status"] = self.status_var.get()
        if not all(data[k] for k in ("customer_name", "phone", "device", "issue", "service_date")):
            messagebox.showwarning("Missing Details", "Please fill in all fields.")
            return None
        try:
            datetime.strptime(data["service_date"], "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Invalid Date", "Enter the date as YYYY-MM-DD.")
            return None
        return data

    def add_record(self):
        data = self.get_form_data()
        if not data:
            return
        with connect_db() as con:
            con.execute("""INSERT INTO service_records
                (customer_name, phone, device, issue, service_date, status)
                VALUES (?, ?, ?, ?, ?, ?)""",
                tuple(data[k] for k in ("customer_name", "phone", "device", "issue", "service_date", "status")))
        self.load_records()
        self.clear_form()
        messagebox.showinfo("Success", "Service record added successfully.")

    def selected_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a record first.")
            return None
        return self.tree.item(selected[0], "values")[0]

    def update_record(self):
        record_id = self.selected_id()
        if record_id is None:
            return
        data = self.get_form_data()
        if not data:
            return
        with connect_db() as con:
            con.execute("""UPDATE service_records SET customer_name=?, phone=?, device=?,
                issue=?, service_date=?, status=? WHERE id=?""",
                tuple(data[k] for k in ("customer_name", "phone", "device", "issue", "service_date", "status")) + (record_id,))
        self.load_records()
        self.clear_form()
        messagebox.showinfo("Success", "Record updated successfully.")

    def delete_record(self):
        record_id = self.selected_id()
        if record_id is None:
            return
        if messagebox.askyesno("Confirm Delete", "Delete the selected service record?"):
            with connect_db() as con:
                con.execute("DELETE FROM service_records WHERE id=?", (record_id,))
            self.load_records()
            self.clear_form()

    def on_select(self, _event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        for key, value in zip(("customer_name", "phone", "device", "issue"), values[1:5]):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, value)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, values[5])
        self.status_var.set(values[6])

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.status_var.set("Pending")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def load_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        with connect_db() as con:
            rows = con.execute("""SELECT id, customer_name, phone, device, issue,
                service_date, status FROM service_records ORDER BY id DESC""").fetchall()
        for row in rows:
            self.tree.insert("", tk.END, values=row)
        self.info_label.config(text=f"{len(rows)} record(s)")

    def create_backup(self):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(BACKUP_DIR, f"service_centre_backup_{timestamp}.db")
        try:
            # SQLite's backup API safely copies a database, including committed data.
            with sqlite3.connect(DB_PATH) as source:
                with sqlite3.connect(backup_path) as destination:
                    source.backup(destination)
            self.info_label.config(text="Backup created")
            messagebox.showinfo("Backup Successful", f"Backup saved at:\n{backup_path}")
        except sqlite3.Error as exc:
            messagebox.showerror("Backup Failed", str(exc))

    def restore_backup(self):
        backup_path = filedialog.askopenfilename(
            title="Select S22 Backup Database",
            initialdir=BACKUP_DIR if os.path.isdir(BACKUP_DIR) else APP_DIR,
            filetypes=[("SQLite database", "*.db"), ("All files", "*.*")]
        )
        if not backup_path:
            return
        if os.path.abspath(backup_path) == os.path.abspath(DB_PATH):
            messagebox.showwarning("Invalid Backup", "Choose a backup file, not the active database.")
            return
        if not messagebox.askyesno(
            "Confirm Restore",
            "Restoring will replace the current service records. Continue?"
        ):
            return
        try:
            # Validate the selected file before replacing the active database.
            with sqlite3.connect(backup_path) as test_db:
                result = test_db.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='service_records'"
                ).fetchone()
                if not result:
                    raise ValueError("This file is not a valid S22 Backup database.")
                test_db.execute("PRAGMA integrity_check").fetchone()

            # Preserve current data automatically before restoring.
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safety_copy = os.path.join(BACKUP_DIR, f"before_restore_{timestamp}.db")
            with sqlite3.connect(DB_PATH) as source:
                with sqlite3.connect(safety_copy) as destination:
                    source.backup(destination)

            with sqlite3.connect(backup_path) as source:
                with sqlite3.connect(DB_PATH) as destination:
                    source.backup(destination)

            self.load_records()
            self.clear_form()
            self.info_label.config(text="Backup restored")
            messagebox.showinfo(
                "Restore Successful",
                f"Data restored successfully.\nPrevious data was saved to:\n{safety_copy}"
            )
        except (sqlite3.Error, OSError, ValueError) as exc:
            messagebox.showerror("Restore Failed", str(exc))


if __name__ == "__main__":
    root = tk.Tk()
    app = S22BackupApp(root)
    root.mainloop()
