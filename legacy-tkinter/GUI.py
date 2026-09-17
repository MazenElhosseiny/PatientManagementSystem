import tkinter as tk
from tkinter import ttk, messagebox
import BLL

credentials = {}
user_session = {}

def populate_appointments():
    for row in appt_tree.get_children():
        appt_tree.delete(row)
    
    appointments = BLL.AppointmentManager.get_appointments(user_session, credentials)
    
    for a in appointments:
        status = "Confirmed" if a.confirmed else "Pending"
        appt_tree.insert("", "end", values=(a.appt_time, a.patient_name, a.clinician_name, status, a.notes))


def open_add_patient_window():
    win = tk.Toplevel(root)
    win.title("Add New Patient")
    win.geometry("400x350")
    
    tk.Label(win, text="Name:").grid(row=0, column=0, pady=5, padx=10, sticky="e")
    name_ent = tk.Entry(win); name_ent.grid(row=0, column=1)
    
    tk.Label(win, text="Address:").grid(row=1, column=0, pady=5, padx=10, sticky="e")
    addr_ent = tk.Entry(win); addr_ent.grid(row=1, column=1)
    
    tk.Label(win, text="Phone (000-000-0000):").grid(row=2, column=0, pady=5, padx=10, sticky="e")
    ph_ent = tk.Entry(win); ph_ent.grid(row=2, column=1)
    
    tk.Label(win, text="DOB (YYYY-MM-DD):").grid(row=3, column=0, pady=5, padx=10, sticky="e")
    dob_ent = tk.Entry(win); dob_ent.grid(row=3, column=1)

    def submit():
        msg = BLL.PatientManager.add_patient(
            name_ent.get().strip(),
            addr_ent.get().strip(),
            ph_ent.get().strip(),
            dob_ent.get().strip(),
            credentials
        )
        if "Success" in msg:
            messagebox.showinfo("Success", msg)
            win.destroy()
        else:
            messagebox.showerror("Error", msg)

    tk.Button(win, text="Save Patient", command=submit).grid(row=4, column=0, columnspan=2, pady=20)

def open_add_appointment_window():
    win = tk.Toplevel(root)
    win.title("Schedule Appointment")
    win.geometry("400x300")

    patient_list = BLL.PatientManager.get_patient_names(credentials)
    clinician_list = BLL.ClinicianManager.get_clinician_names(credentials) 

    pat_combo = ttk.Combobox(win, values=patient_list, state="readonly")
    clin_combo = ttk.Combobox(win, values=clinician_list, state="readonly")

    tk.Label(win, text="Select Patient:").grid(row=0, column=0, pady=10, padx=10, sticky="e")
    pat_combo = ttk.Combobox(win, values=patient_list, state="readonly")
    pat_combo.grid(row=0, column=1)

    tk.Label(win, text="Select Clinician:").grid(row=1, column=0, pady=10, padx=10, sticky="e")
    clin_combo = ttk.Combobox(win, values=clinician_list, state="readonly")
    clin_combo.grid(row=1, column=1)

    tk.Label(win, text="Date/Time (YYYY-MM-DD HH:MM:SS):").grid(row=2, column=0, pady=10, padx=10, sticky="e")
    dt_ent = tk.Entry(win)
    dt_ent.insert(0, "2024-06-10 09:00:00")
    dt_ent.grid(row=2, column=1)

    def submit():
        patient = pat_combo.get()
        clinician = clin_combo.get()
        date_time = dt_ent.get().strip()

        response = BLL.AppointmentManager.add_appointment(
            patient, 
            clinician, 
            date_time, 
            credentials
        )

        if "Success" in response:
            messagebox.showinfo("Success", response)
            populate_appointments()
            win.destroy()
        else:
            messagebox.showerror("Scheduling Error", response)

    tk.Button(win, text="Confirm Appointment", command=submit, bg="green", fg="white").grid(row=3, column=0, columnspan=2, pady=20)

def delete_selected_appointment():
    selected = appt_tree.focus()
    if not selected:
        messagebox.showwarning("Selection Required", "Please select a row first.")
        return

    values = appt_tree.item(selected, 'values')
    if messagebox.askyesno("Confirm Delete", f"Delete appt for {values[1]}?"):
        response = BLL.AppointmentManager.delete_appointment(values[1], values[0], credentials)
        
        if "Error" in response:
            messagebox.showerror("Error", response)
        else:
            messagebox.showinfo("Success", response)
            populate_appointments()

def open_edit_notes_window():
    selected = appt_tree.focus()
    if not selected: return
    
    if user_session.get('role') != 'Clinician':
        messagebox.showerror("Denied", "Only Clinicians can edit notes.")
        return

    vals = appt_tree.item(selected, 'values')
    
    win = tk.Toplevel(root)
    win.title("Edit Notes")
    
    tk.Label(win, text=f"Patient: {vals[1]}").pack()
    txt = tk.Text(win, height=10, width=40)
    txt.insert("1.0", vals[4])
    txt.pack(padx=10, pady=10)

    def save():
        resp = BLL.AppointmentManager.update_notes(
            user_session['id'], vals[1], vals[0], txt.get("1.0", "end-1c"), credentials
        )
        messagebox.showinfo("Status", resp)
        if "Success" in resp:
            populate_appointments()
            win.destroy()

    tk.Button(win, text="Save", command=save).pack(pady=5)



def open_charges_report():
    win = tk.Toplevel(root)
    win.title("Pending Charges Report")
    win.geometry("450x300")

    cols = ("Clinician Name", "Total Pending Charges")
    report_tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        report_tree.heading(c, text=c)
        report_tree.column(c, width=210)
    report_tree.pack(fill="both", expand=True, padx=10, pady=10)

    data = BLL.ReportManager.get_charges_summary(credentials)
    for item in data:
        formatted_total = f"${item.total_charges:,.2f}"
        report_tree.insert("", "end", values=(item.patient_name, formatted_total))

def do_login():
    host = host_entry.get().strip()
    port = port_entry.get().strip()
    sql_user = sql_user_entry.get().strip()
    sql_pass = sql_pass_entry.get().strip()
    
    ok, err, creds = BLL.AuthManager.validate_connection(host, port, sql_user, sql_pass)
    
    if ok:
        app_user = app_user_entry.get().strip()
        app_pass = app_pass_entry.get().strip()
        
        success, result = BLL.AuthManager.login(app_user, app_pass, creds)
        
        if success:
            credentials.update(creds)
            user_session.update(result)
            login_frame.grid_remove()
            
            is_pcc = (user_session.get('role') == 'PCC')
            
            delete_btn.config(state="normal" if is_pcc else "disabled")
            report_btn.config(state="normal" if is_pcc else "disabled")
            sched_btn.config(state="normal" if is_pcc else "disabled")
            add_p_btn.config(state="normal" if is_pcc else "disabled")
            
            populate_appointments()
            main_frame.grid(row=0, column=0, sticky="nsew")
        else:
            messagebox.showerror("Login Error", result)
    else:
        messagebox.showerror("SQL Connection Error", f"Database rejected credentials.\n{err}")


root = tk.Tk()
root.title("Patient Management System")
root.geometry("950x700")
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)


login_frame = tk.LabelFrame(root, text="System Login", padx=20, pady=20)
login_frame.grid(row=0, column=0)

fields = [("Host", host_entry := tk.Entry(login_frame)),
          ("Port", port_entry := tk.Entry(login_frame)),
          ("SQL User", sql_user_entry := tk.Entry(login_frame)),
          ("SQL Pass", sql_pass_entry := tk.Entry(login_frame, show="*")),
          ("App User", app_user_entry := tk.Entry(login_frame)),
          ("App Pass", app_pass_entry := tk.Entry(login_frame, show="*"))]

for i, (label, entry) in enumerate(fields):
    tk.Label(login_frame, text=f"{label}:").grid(row=i, column=0, sticky="e", pady=2)
    entry.grid(row=i, column=1, pady=2)
    if label == "Host": entry.insert(0, "localhost")
    if label == "Port": entry.insert(0, "3306")
    if label == "SQL User": entry.insert(0, "root")

tk.Button(login_frame, text="Sign In", command=do_login, width=15).grid(row=6, column=0, columnspan=2, pady=15)

main_frame = tk.Frame(root)

btn_frm = tk.Frame(main_frame)
btn_frm.grid(row=0, column=0, sticky="w", padx=10, pady=10)

edit_btn = tk.Button(btn_frm, text="Edit Notes", command=open_edit_notes_window)
edit_btn.pack(side="left", padx=5)

sched_btn = tk.Button(btn_frm, text="Schedule Appointment", command=open_add_appointment_window)
sched_btn.pack(side="left", padx=5)

add_p_btn = tk.Button(btn_frm, text="Add Patient", command=open_add_patient_window)
add_p_btn.pack(side="left", padx=5)

delete_btn = tk.Button(btn_frm, text="Delete Appointment", command=delete_selected_appointment, fg="red")
delete_btn.pack(side="left", padx=5)

report_btn = tk.Button(btn_frm, text="Charges Report", command=open_charges_report)
report_btn.pack(side="left", padx=5)

tk.Button(btn_frm, text="Refresh List", command=populate_appointments).pack(side="left", padx=5)

appt_tree = ttk.Treeview(main_frame, columns=("T", "P", "C", "S", "N"), show="headings", height=20)
cols = [("T", "Time", 150), ("P", "Patient", 180), ("C", "Clinician", 180), ("S", "Status", 100), ("N", "Notes", 250)]
for cid, name, width in cols:
    appt_tree.heading(cid, text=name)
    appt_tree.column(cid, width=width)

appt_tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
main_frame.grid_rowconfigure(1, weight=1)

root.mainloop()
