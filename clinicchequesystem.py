# ============================================================
# Clinic Queue System + LOGIN + REAL-TIME CHARTS + COLORS
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

USERNAME = "GROUP 3"
PASSWORD = "1234"

queue_list = []
patient_counter = 1
served_history = []


# ============================================================
# LOGIN SCREEN (COLORED)
# ============================================================
def check_login():
    if entry_user.get() == USERNAME and entry_pass.get() == PASSWORD:
        login_window.destroy()
        open_app()
    else:
        messagebox.showerror("Login Failed", "Wrong username or password")


def login_screen():
    global login_window, entry_user, entry_pass

    login_window = tk.Tk()
    login_window.title("Clinic Login")
    login_window.geometry("350x220")
    login_window.configure(bg="#0f172a")  # dark blue

    tk.Label(login_window, text="Clinic System Login",
             font=("Arial", 16, "bold"),
             fg="white", bg="#0f172a").pack(pady=15)

    tk.Label(login_window, text="Username",
             fg="white", bg="#0f172a").pack()
    entry_user = tk.Entry(login_window, bg="#1e293b", fg="white", insertbackground="white")
    entry_user.pack()

    tk.Label(login_window, text="Password",
             fg="white", bg="#0f172a").pack()
    entry_pass = tk.Entry(login_window, show="*", bg="#1e293b", fg="white", insertbackground="white")
    entry_pass.pack()

    tk.Button(login_window, text="LOGIN",
              command=check_login,
              bg="#22c55e", fg="white",
              font=("Arial", 11, "bold")).pack(pady=15)

    login_window.mainloop()


# ============================================================
# MAIN APP
# ============================================================
def open_app():
    global root, tree, canvas
    global entry_name, entry_age, gender_var, dept_var, priority_var

    root = tk.Tk()
    root.title("Clinic Queue System")
    root.geometry("1250x750")
    root.configure(bg="#f1f5f9")  # light gray

    # ================= HEADER =================
    header = tk.Frame(root, bg="#16a34a", height=60)
    header.pack(fill="x")

    tk.Label(header,
             text="Clinic Queue Management System",
             bg="#16a34a", fg="white",
             font=("Arial", 18, "bold")).pack()

    # ================= FORM =================
    form = tk.Frame(root, bg="#f1f5f9")
    form.pack(side="left", padx=15, pady=10)

    def label(text):
        return tk.Label(form, text=text, bg="#f1f5f9", fg="#0f172a")

    label("Name").pack()
    entry_name = tk.Entry(form, bg="white")
    entry_name.pack()

    label("Age").pack()
    entry_age = tk.Entry(form, bg="white")
    entry_age.pack()

    gender_var = tk.StringVar(value="Male")
    tk.Radiobutton(form, text="Male", variable=gender_var,
                   value="Male", bg="#f1f5f9").pack()
    tk.Radiobutton(form, text="Female", variable=gender_var,
                   value="Female", bg="#f1f5f9").pack()

    dept_var = tk.StringVar(value="General")
    ttk.Combobox(form, textvariable=dept_var,
                 values=["General","Maternity","Pediatrics","Surgery","Pharmacy"]).pack()

    priority_var = tk.StringVar(value="Normal")
    ttk.Combobox(form, textvariable=priority_var,
                 values=["Normal","Urgent","Emergency"]).pack()

    # ================= BUTTONS (COLORED) =================
    tk.Button(form, text="➕ Add Patient",
              bg="#22c55e", fg="white",
              command=lambda: add_patient()).pack(pady=5)

    tk.Button(form, text="⚡ Serve Patient",
              bg="#3b82f6", fg="white",
              command=lambda: serve_patient()).pack(pady=5)

    tk.Button(form, text="🗑 Delete",
              bg="#ef4444", fg="white",
              command=lambda: delete_patient()).pack(pady=5)

    # ================= TABLE =================
    cols = ("ID","Name","Age","Gender","Dept","Priority","Time","Status")
    tree = ttk.Treeview(root, columns=cols, show="headings", height=14)

    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=100)

    tree.pack()

    # COLOR ROW TAGS
    tree.tag_configure("Emergency", background="#fecaca")  # red
    tree.tag_configure("Urgent", background="#fde68a")     # yellow
    tree.tag_configure("Normal", background="#dcfce7")     # green

    # ================= FUNCTIONS =================
    def refresh():
        for i in tree.get_children():
            tree.delete(i)

        for p in queue_list:
            tree.insert("", "end",
                        values=(p["id"], p["name"], p["age"], p["gender"],
                                p["department"], p["priority"], p["time"], p["status"]),
                        tags=(p["priority"],))

        update_stats()
        update_charts()

    def add_patient():
        global patient_counter

        p = {
            "id": f"P{patient_counter:03d}",
            "name": entry_name.get(),
            "age": entry_age.get(),
            "gender": gender_var.get(),
            "department": dept_var.get(),
            "priority": priority_var.get(),
            "time": datetime.now().strftime("%H:%M:%S"),
            "status": "Waiting"
        }

        queue_list.append(p)
        patient_counter += 1
        refresh()

    def serve_patient():
        waiting = [p for p in queue_list if p["status"] == "Waiting"]
        if not waiting:
            return

        priority_order = {"Emergency": 0, "Urgent": 1, "Normal": 2}
        next_p = min(waiting, key=lambda x: priority_order[x["priority"]])

        next_p["status"] = "Served"
        served_history.append(datetime.now())

        refresh()

    def delete_patient():
        selected = tree.selection()
        if not selected:
            return

        pid = tree.item(selected[0])["values"][0]
        queue_list[:] = [p for p in queue_list if p["id"] != pid]
        refresh()

    # ================= STATS =================
    stats = tk.Frame(root, bg="#f1f5f9")
    stats.pack()

    lbl_total = tk.Label(stats, text="Total: 0", fg="#0f172a", bg="#f1f5f9")
    lbl_waiting = tk.Label(stats, text="Waiting: 0", fg="#2563eb", bg="#f1f5f9")
    lbl_served = tk.Label(stats, text="Served: 0", fg="#16a34a", bg="#f1f5f9")

    lbl_total.grid(row=0, column=0)
    lbl_waiting.grid(row=0, column=1)
    lbl_served.grid(row=0, column=2)

    def update_stats():
        lbl_total.config(text=f"Total: {len(queue_list)}")
        lbl_waiting.config(text=f"Waiting: {sum(1 for p in queue_list if p['status']=='Waiting')}")
        lbl_served.config(text=f"Served: {sum(1 for p in queue_list if p['status']=='Served')}")

    # ================= CHARTS (COLORED) =================
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(10, 3))

    def update_charts():
        ax1.clear()
        ax2.clear()
        ax3.clear()

        # BAR (blue-green)
        dept = {}
        for p in queue_list:
            dept[p["department"]] = dept.get(p["department"], 0) + 1

        ax1.bar(dept.keys(), dept.values(), color="#3b82f6")
        ax1.set_title("Departments")

        # PIE (green/red/yellow)
        pri = {"Emergency":0,"Urgent":0,"Normal":0}
        for p in queue_list:
            pri[p["priority"]] += 1

        ax2.pie(pri.values(),
                labels=pri.keys(),
                colors=["#ef4444","#f59e0b","#22c55e"],
                autopct="%1.0f%%")
        ax2.set_title("Priority")

        # LINE (purple)
        ax3.plot(range(len(served_history)), color="#8b5cf6")
        ax3.set_title("Served Trend")

        canvas.draw()

    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack()

    refresh()
    root.mainloop()


# START
login_screen()