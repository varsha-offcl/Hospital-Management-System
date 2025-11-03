import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from tkcalendar import DateEntry
from datetime import datetime
import tkinter.ttk as ttk

#DATABASE CONNECTION 
def connect_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="2812",  # change in production
            database="working"
        )
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Error: {err}")
        return None

#LOGIN WINDOW 
def show_login():
    def login():
        user = entry_user.get().strip()
        pwd = entry_pass.get().strip()
        if user == "admin" and pwd == "admin123":
            login_win.destroy()
            show_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    login_win = tk.Tk()
    login_win.title("Login")
    login_win.geometry("300x200")
    login_win.config(bg="#f0f0f0")

    tk.Label(login_win, text="Username:", bg="#f0f0f0").pack(pady=5)
    entry_user = tk.Entry(login_win, width=30)
    entry_user.pack(pady=5)

    tk.Label(login_win, text="Password:", bg="#f0f0f0").pack(pady=5)
    entry_pass = tk.Entry(login_win, width=30, show="*")
    entry_pass.pack(pady=5)

    tk.Button(login_win, text="Login", command=login, bg="#4CAF50", fg="white").pack(pady=10)
    login_win.mainloop()

#DASHBOARD WINDOW
def show_dashboard():
    dashboard = tk.Tk()
    dashboard.title("Hospital Dashboard")
    dashboard.geometry("400x350")
    dashboard.config(bg="#eaf6f6")

    tk.Label(dashboard, text="Welcome to Hospital Management System", bg="#eaf6f6", font=("Arial", 14)).pack(pady=20)
    tk.Button(dashboard, text="Manage Patients", width=25, bg="#3F51B5", fg="white", command=lambda: [print("Clicked Patient"), show_patient_window()]).pack(pady=5)
    tk.Button(dashboard, text="Appointments", width=25, bg="#2196F3", fg="white", command=show_appointments).pack(pady=5)
    tk.Button(dashboard, text="Doctors", width=25, bg="#9C27B0", fg="white", command=show_doctors).pack(pady=5)
    tk.Button(dashboard, text="Billing", width=25, bg="#4CAF50", fg="white", command=show_billing).pack(pady=5)
    tk.Button(dashboard, text="Patient Records", width=25, bg="#FF5722", fg="white", command=show_patient_records).pack(pady=5)

    dashboard.mainloop()

#MODULE PLACEHOLDERS 
def show_appointments():
    app_win = tk.Toplevel()
    app_win.title("Appointments")
    app_win.geometry("900x600")
    app_win.config(bg="#f0f0f0")

    def create_time_picker(parent):
        time_frame = tk.Frame(parent, bg="#ffffff")
        
        # Hour dropdown
        hours = [f"{i:02d}" for i in range(24)]
        hour_var = tk.StringVar()
        hour_combo = ttk.Combobox(time_frame, textvariable=hour_var, values=hours, width=3, state="readonly")
        hour_combo.set("12")
        hour_combo.pack(side=tk.LEFT, padx=2)
        
        # Minute dropdown
        minutes = [f"{i:02d}" for i in range(60)]
        minute_var = tk.StringVar()
        minute_combo = ttk.Combobox(time_frame, textvariable=minute_var, values=minutes, width=3, state="readonly")
        minute_combo.set("00")
        minute_combo.pack(side=tk.LEFT, padx=2)
        
        # AM/PM dropdown
        ampm_var = tk.StringVar()
        ampm_combo = ttk.Combobox(time_frame, textvariable=ampm_var, values=["AM", "PM"], width=3, state="readonly")
        ampm_combo.set("AM")
        ampm_combo.pack(side=tk.LEFT, padx=2)
        
        return time_frame, hour_var, minute_var, ampm_var

    def get_time_from_picker(hour_var, minute_var, ampm_var):
        hour = int(hour_var.get())
        minute = minute_var.get()
        ampm = ampm_var.get()
        
        # Convert to 24-hour format
        if ampm == "PM" and hour != 12:
            hour += 12
        elif ampm == "AM" and hour == 12:
            hour = 0
            
        return f"{hour:02d}:{minute}"

    def load_patient_doctor_lists():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT patient_id, name FROM patients")
                patients = cursor.fetchall()
                patient_map.update({f"{name} (ID: {pid})": pid for pid, name in patients})
                combo_patient['values'] = list(patient_map.keys())

                cursor.execute("SELECT doctor_id, name FROM doctors")
                doctors = cursor.fetchall()
                doctor_map.update({f"{name} (ID: {did})": did for did, name in doctors})
                combo_doctor['values'] = list(doctor_map.keys())

                conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Could not load patients/doctors:\n{e}")

    def add_appointment():
        pname = combo_patient.get()
        dname = combo_doctor.get()
        date = date_picker.get_date().strftime("%Y-%m-%d")
        time = get_time_from_picker(hour_var, minute_var, ampm_var)
        status = combo_status.get()

        if not pname or not dname or not date or not time or not status:
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return

        patient_id = patient_map.get(pname)
        doctor_id = doctor_map.get(dname)

        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO appointments (patient_id, doctor_id, date, time, status)
                    VALUES (%s, %s, %s, %s, %s)
                """, (patient_id, doctor_id, date, time, status))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Appointment added successfully.")
                clear_fields()
                view_appointments()
        except Exception as e:
            messagebox.showerror("Error", f"Could not add appointment:\n{e}")

    def view_appointments():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT a.app_id, p.name as patient_name, d.name as doctor_name, 
                           a.date, a.time, a.status
                    FROM appointments a
                    JOIN patients p ON a.patient_id = p.patient_id
                    JOIN doctors d ON a.doctor_id = d.doctor_id
                    ORDER BY a.date DESC, a.time DESC
                """)
                records = cursor.fetchall()
                conn.close()

                # Clear existing items
                for item in tree.get_children():
                    tree.delete(item)

                # Insert new records
                for record in records:
                    tree.insert("", tk.END, values=record)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load appointments:\n{e}")

    def delete_appointment():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a record to delete.")
            return

        confirm = messagebox.askyesno("Confirm", "Delete this appointment?")
        if not confirm:
            return

        try:
            appt_id = tree.item(selected, 'values')[0]
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM appointments WHERE app_id = %s", (appt_id,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Deleted", "Appointment deleted successfully.")
                view_appointments()
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete appointment:\n{e}")

    def clear_fields():
        combo_patient.set("")
        combo_doctor.set("")
        date_picker.set_date(datetime.now())
        hour_var.set("12")
        minute_var.set("00")
        ampm_var.set("AM")
        combo_status.set("")

    # Input Frame
    frame_input = tk.LabelFrame(app_win, text="Add Appointment", padx=10, pady=10, bg="#ffffff")
    frame_input.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_input, text="Patient:", bg="#ffffff").grid(row=0, column=0, sticky="e")
    combo_patient = ttk.Combobox(frame_input, width=30)
    combo_patient.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Doctor:", bg="#ffffff").grid(row=1, column=0, sticky="e")
    combo_doctor = ttk.Combobox(frame_input, width=30)
    combo_doctor.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Date:", bg="#ffffff").grid(row=0, column=2, sticky="e")
    date_picker = DateEntry(frame_input, width=25, background='darkblue',
                           foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
    date_picker.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_input, text="Time:", bg="#ffffff").grid(row=1, column=2, sticky="e")
    time_frame, hour_var, minute_var, ampm_var = create_time_picker(frame_input)
    time_frame.grid(row=1, column=3, padx=5, pady=5, sticky="w")

    tk.Label(frame_input, text="Status:", bg="#ffffff").grid(row=2, column=0, sticky="e")
    combo_status = ttk.Combobox(frame_input, values=["scheduled", "completed", "cancelled"], width=30)
    combo_status.grid(row=2, column=1, padx=5, pady=5)

    tk.Button(frame_input, text="Add Appointment", bg="#4CAF50", fg="white", command=add_appointment).grid(row=2, column=3, sticky="e", pady=10)

    # Table Frame
    frame_table = tk.LabelFrame(app_win, text="Appointments", padx=10, pady=10, bg="#ffffff")
    frame_table.pack(fill="both", expand=True, padx=10, pady=10)

    columns = ("ID", "Patient", "Doctor", "Date", "Time", "Status")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)

    tree.pack(fill="both", expand=True)

    scroll_y = tk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll_y.set)
    scroll_y.pack(side="right", fill="y")

    # Button Frame
    btn_frame = tk.Frame(app_win, bg="#f0f0f0")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Refresh", width=20, bg="#2196F3", fg="white", command=view_appointments).grid(row=0, column=0, padx=10)
    tk.Button(btn_frame, text="Delete Selected", width=20, bg="#f44336", fg="white", command=delete_appointment).grid(row=0, column=1, padx=10)
    tk.Button(btn_frame, text="Clear Fields", width=20, bg="#9E9E9E", fg="white", command=clear_fields).grid(row=0, column=2, padx=10)

    # Dicts to map names to IDs
    patient_map = {}
    doctor_map = {}

    load_patient_doctor_lists()
    view_appointments()

def show_billing():
    billing_win = tk.Toplevel()
    billing_win.title("Billing Management")
    billing_win.geometry("900x600")
    billing_win.config(bg="#f0f0f0")

    def update_bill_status():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a bill to update.")
            return

        values = tree.item(selected, 'values')
        if values[3] == "paid":
            messagebox.showinfo("Already Paid", "This bill is already marked as paid.")
            return

        confirm = messagebox.askyesno("Confirm", "Mark this bill as paid?")
        if not confirm:
            return

        try:
            bill_id = values[0]
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE bills SET status = 'paid' WHERE bill_id = %s", (bill_id,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Bill status updated to paid.")
                view_bills()
        except Exception as e:
            messagebox.showerror("Error", f"Could not update bill status:\n{e}")

    def add_bill():
        patient_id = combo_patient.get().split("(ID: ")[1].rstrip(")")
        amount = entry_amount.get().strip()
        status = combo_status.get()
        date = date_picker.get_date().strftime("%Y-%m-%d")

        if not all([patient_id, amount, status]):
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return

        try:
            amount = float(amount)
            if amount <= 0:
                messagebox.showerror("Invalid Input", "Amount must be greater than 0.")
                return
        except ValueError:
            messagebox.showerror("Invalid Input", "Amount must be a valid number.")
            return

        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO bills (patient_id, amount, status, date)
                    VALUES (%s, %s, %s, %s)
                """, (patient_id, amount, status, date))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Bill added successfully.")
                clear_fields()
                view_bills()
        except Exception as e:
            messagebox.showerror("Error", f"Could not add bill:\n{e}")

    def view_bills():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT b.bill_id, p.name, b.amount, b.status, b.date
                    FROM bills b
                    JOIN patients p ON b.patient_id = p.patient_id
                """)
                records = cursor.fetchall()
                conn.close()

                for row in tree.get_children():
                    tree.delete(row)

                for row in records:
                    tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Could not retrieve records:\n{e}")

    def clear_fields():
        combo_patient.set("")
        entry_amount.delete(0, tk.END)
        combo_status.set("")
        date_picker.set_date(datetime.now())

    def load_patients():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT patient_id, name FROM patients")
                patients = cursor.fetchall()
                combo_patient['values'] = [f"{name} (ID: {pid})" for pid, name in patients]
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Could not load patients:\n{e}")

    frame_input = tk.LabelFrame(billing_win, text="Add New Bill", padx=10, pady=10, bg="#ffffff")
    frame_input.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_input, text="Patient:", bg="#ffffff").grid(row=0, column=0, sticky="e")
    combo_patient = ttk.Combobox(frame_input, width=30)
    combo_patient.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Amount:", bg="#ffffff").grid(row=0, column=2, sticky="e")
    entry_amount = tk.Entry(frame_input, width=30)
    entry_amount.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_input, text="Status:", bg="#ffffff").grid(row=1, column=0, sticky="e")
    combo_status = ttk.Combobox(frame_input, values=["paid", "unpaid"], width=30)
    combo_status.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Date:", bg="#ffffff").grid(row=1, column=2, sticky="e")
    date_picker = DateEntry(frame_input, width=27, background='darkblue',
                           foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
    date_picker.grid(row=1, column=3, padx=5, pady=5)

    tk.Button(frame_input, text="Add Bill", bg="#4CAF50", fg="white", command=add_bill).grid(row=2, column=3, sticky="e", pady=10)

    frame_table = tk.LabelFrame(billing_win, text="Billing Records", padx=10, pady=10, bg="#ffffff")
    frame_table.pack(fill="both", expand=True, padx=10, pady=10)

    columns = ("Bill ID", "Patient Name", "Amount", "Status", "Date")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)

    tree.pack(fill="both", expand=True)

    scroll_y = tk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll_y.set)
    scroll_y.pack(side="right", fill="y")

    btn_frame = tk.Frame(billing_win, bg="#f0f0f0")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Refresh List", width=20, command=view_bills, bg="#2196F3", fg="white").grid(row=0, column=0, padx=10)
    tk.Button(btn_frame, text="Mark as Paid", width=20, command=update_bill_status, bg="#4CAF50", fg="white").grid(row=0, column=1, padx=10)
    tk.Button(btn_frame, text="Clear Fields", width=20, command=clear_fields, bg="#9E9E9E", fg="white").grid(row=0, column=2, padx=10)

    load_patients()
    view_bills()

def show_patient_records():
    records_win = tk.Toplevel()
    # records_win.title("Patient Records")
    records_win.geometry("900x600")
    records_win.config(bg="#f0f0f0")

    def add_record():
        patient_id = combo_patient.get().split("(ID: ")[1].rstrip(")")
        diagnosis = entry_diagnosis.get().strip()
        treatment = entry_treatment.get().strip()
        date = date_picker.get_date().strftime("%Y-%m-%d")

        if not all([patient_id, diagnosis, treatment]):
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return

        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO records (patient_id, diagnosis, treatment, date)
                    VALUES (%s, %s, %s, %s)
                """, (patient_id, diagnosis, treatment, date))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Record added successfully.")
                clear_fields()
                view_records()
        except Exception as e:
            messagebox.showerror("Error", f"Could not add record:\n{e}")

    def view_records():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT r.record_id, p.name, r.diagnosis, r.treatment, r.date
                    FROM records r
                    JOIN patients p ON r.patient_id = p.patient_id
                """)
                records = cursor.fetchall()
                conn.close()

                for row in tree.get_children():
                    tree.delete(row)

                for row in records:
                    tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Could not retrieve records:\n{e}")

    def clear_fields():
        combo_patient.set("")
        entry_diagnosis.delete(0, tk.END)
        entry_treatment.delete(0, tk.END)
        date_picker.set_date(datetime.now())

    def load_patients():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT patient_id, name FROM patients")
                patients = cursor.fetchall()
                combo_patient['values'] = [f"{name} (ID: {pid})" for pid, name in patients]
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Could not load patients:\n{e}")

    frame_input = tk.LabelFrame(records_win, text="Add New Record", padx=10, pady=10, bg="#ffffff")
    frame_input.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_input, text="Patient:", bg="#ffffff").grid(row=0, column=0, sticky="e")
    combo_patient = ttk.Combobox(frame_input, width=30)
    combo_patient.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Diagnosis:", bg="#ffffff").grid(row=0, column=2, sticky="e")
    entry_diagnosis = tk.Entry(frame_input, width=30)
    entry_diagnosis.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_input, text="Treatment:", bg="#ffffff").grid(row=1, column=0, sticky="e")
    entry_treatment = tk.Entry(frame_input, width=30)
    entry_treatment.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Date:", bg="#ffffff").grid(row=1, column=2, sticky="e")
    date_picker = DateEntry(frame_input, width=27, background='darkblue',
                           foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
    date_picker.grid(row=1, column=3, padx=5, pady=5)

    tk.Button(frame_input, text="Add Record", bg="#4CAF50", fg="white", command=add_record).grid(row=2, column=3, sticky="e", pady=10)

    frame_table = tk.LabelFrame(records_win, text="Patient Records", padx=10, pady=10, bg="#ffffff")
    frame_table.pack(fill="both", expand=True, padx=10, pady=10)

    columns = ("Record ID", "Patient Name", "Diagnosis", "Treatment", "Date")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)

    tree.pack(fill="both", expand=True)

    scroll_y = tk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll_y.set)
    scroll_y.pack(side="right", fill="y")

    btn_frame = tk.Frame(records_win, bg="#f0f0f0")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Refresh List", width=20, command=view_records, bg="#2196F3", fg="white").grid(row=0, column=0, padx=10)
    tk.Button(btn_frame, text="Clear Fields", width=20, command=clear_fields, bg="#9E9E9E", fg="white").grid(row=0, column=1, padx=10)

    load_patients()
    view_records()

def show_doctors():
    doc_win = tk.Toplevel()
    doc_win.title("Doctor Management")
    doc_win.geometry("800x600")
    doc_win.config(bg="#f0f0f0")

    def add_doctor():
        name = entry_name.get().strip()
        specialization = entry_specialization.get().strip()
        phone = entry_phone.get().strip()
        email = entry_email.get().strip()

        if not name or not specialization or not phone or not email:
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return

        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO doctors (name, specialization, phone, email) VALUES (%s, %s, %s, %s)",
                               (name, specialization, phone, email))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Doctor record added successfully.")
                clear_fields()
                view_doctors()
        except Exception as e:
            messagebox.showerror("Error", f"Could not add doctor:\n{e}")

    def view_doctors():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM doctors")
                records = cursor.fetchall()
                conn.close()

                for row in tree.get_children():
                    tree.delete(row)

                for row in records:
                    tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Could not retrieve records:\n{e}")

    def delete_doctor():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a record to delete.")
            return

        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this doctor?")
        if not confirm:
            return

        try:
            values = tree.item(selected, 'values')
            doctor_id = values[0]
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM doctors WHERE doctor_id = %s", (doctor_id,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Deleted", "Doctor record deleted successfully.")
                view_doctors()
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete doctor:\n{e}")

    def clear_fields():
        entry_name.delete(0, tk.END)
        entry_specialization.delete(0, tk.END)
        entry_phone.delete(0, tk.END)
        entry_email.delete(0, tk.END)

    frame_input = tk.LabelFrame(doc_win, text="Add New Doctor", padx=10, pady=10, bg="#f9f9f9")
    frame_input.pack(padx=10, pady=10, fill="x")

    tk.Label(frame_input, text="Name:", bg="#f9f9f9").grid(row=0, column=0, sticky="e")
    entry_name = tk.Entry(frame_input, width=30)
    entry_name.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Specialization:", bg="#f9f9f9").grid(row=1, column=0, sticky="e")
    entry_specialization = tk.Entry(frame_input, width=30)
    entry_specialization.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Phone:", bg="#f9f9f9").grid(row=0, column=2, sticky="e")
    entry_phone = tk.Entry(frame_input, width=30)
    entry_phone.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_input, text="Email:", bg="#f9f9f9").grid(row=1, column=2, sticky="e")
    entry_email = tk.Entry(frame_input, width=30)
    entry_email.grid(row=1, column=3, padx=5, pady=5)

    tk.Button(frame_input, text="Add Doctor", bg="#4CAF50", fg="white", command=add_doctor).grid(row=2, column=3, sticky="e", pady=10)

    frame_table = tk.LabelFrame(doc_win, text="Doctor Records", padx=10, pady=10, bg="#f9f9f9")
    frame_table.pack(padx=10, pady=10, fill="both", expand=True)

    columns = ("ID", "Name", "Specialization", "Phone", "Email")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120)

    tree.pack(fill="both", expand=True)

    scroll_y = tk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll_y.set)
    scroll_y.pack(side="right", fill="y")

    btn_frame = tk.Frame(doc_win, bg="#f0f0f0")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Refresh List", width=20, command=view_doctors, bg="#2196F3", fg="white").grid(row=0, column=0, padx=10)
    tk.Button(btn_frame, text="Delete Selected", width=20, command=delete_doctor, bg="#f44336", fg="white").grid(row=0, column=1, padx=10)
    tk.Button(btn_frame, text="Clear Fields", width=20, command=clear_fields, bg="#9E9E9E", fg="white").grid(row=0, column=2, padx=10)

    view_doctors()

#PATIENT WINDOW 
def show_patient_window():
    patient_win = tk.Toplevel()
    patient_win.title("Patient Management")
    patient_win.geometry("1000x600")
    patient_win.config(bg="#f0f0f0")

    def add_patient():
        name = entry_name.get().strip()
        age = entry_age.get().strip()
        gender = combo_gender.get()
        contact = entry_contact.get().strip()
        address = entry_address.get().strip()
        disease = entry_disease.get().strip()
        admitted_date = date_picker.get_date().strftime("%Y-%m-%d")

        if not all([name, age, gender, contact, address, disease]):
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return

        if not age.isdigit() or int(age) <= 0:
            messagebox.showerror("Invalid Input", "Age must be a positive number.")
            return

        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO patients (name, age, gender, contact, address, disease, admitted_date) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (name, int(age), gender, contact, address, disease, admitted_date))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Patient record added successfully.")
                clear_fields()
                view_patients()
        except Exception as e:
            messagebox.showerror("Error", f"Could not add patient:\n{e}")

    def view_patients():
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM patients")
                records = cursor.fetchall()
                conn.close()

                for row in tree.get_children():
                    tree.delete(row)

                for row in records:
                    tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Could not retrieve records:\n{e}")

    def delete_patient():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a record to delete.")
            return

        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this patient?")
        if not confirm:
            return

        try:
            values = tree.item(selected, 'values')
            patient_id = values[0]
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM patients WHERE patient_id = %s", (patient_id,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Deleted", "Patient record deleted successfully.")
                view_patients()
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete patient:\n{e}")

    def clear_fields():
        entry_name.delete(0, tk.END)
        entry_age.delete(0, tk.END)
        combo_gender.set("")
        entry_contact.delete(0, tk.END)
        entry_address.delete(0, tk.END)
        entry_disease.delete(0, tk.END)
        date_picker.set_date(datetime.now())

    frame_input = tk.LabelFrame(patient_win, text="Add New Patient", padx=10, pady=10, bg="#f9f9f9")
    frame_input.pack(padx=10, pady=10, fill="x")

    # First row
    tk.Label(frame_input, text="Name:", bg="#f9f9f9").grid(row=0, column=0, sticky="e")
    entry_name = tk.Entry(frame_input, width=30)
    entry_name.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Age:", bg="#f9f9f9").grid(row=0, column=2, sticky="e")
    entry_age = tk.Entry(frame_input, width=30)
    entry_age.grid(row=0, column=3, padx=5, pady=5)

    # Second row
    tk.Label(frame_input, text="Gender:", bg="#f9f9f9").grid(row=1, column=0, sticky="e")
    combo_gender = ttk.Combobox(frame_input, values=["Male", "Female", "Other"], width=27)
    combo_gender.grid(row=1, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Contact:", bg="#f9f9f9").grid(row=1, column=2, sticky="e")
    entry_contact = tk.Entry(frame_input, width=30)
    entry_contact.grid(row=1, column=3, padx=5, pady=5)

    # Third row
    tk.Label(frame_input, text="Address:", bg="#f9f9f9").grid(row=2, column=0, sticky="e")
    entry_address = tk.Entry(frame_input, width=30)
    entry_address.grid(row=2, column=1, padx=5, pady=5)

    tk.Label(frame_input, text="Disease:", bg="#f9f9f9").grid(row=2, column=2, sticky="e")
    entry_disease = tk.Entry(frame_input, width=30)
    entry_disease.grid(row=2, column=3, padx=5, pady=5)

    # Fourth row
    tk.Label(frame_input, text="Admitted Date:", bg="#f9f9f9").grid(row=3, column=0, sticky="e")
    date_picker = DateEntry(frame_input, width=27, background='darkblue',
                           foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
    date_picker.grid(row=3, column=1, padx=5, pady=5)

    tk.Button(frame_input, text="Add Patient", bg="#4CAF50", fg="white", command=add_patient).grid(row=3, column=3, sticky="e", pady=10)

    frame_table = tk.LabelFrame(patient_win, text="Patient Records", padx=10, pady=10, bg="#f9f9f9")
    frame_table.pack(padx=10, pady=10, fill="both", expand=True)

    columns = ("ID", "Name", "Age", "Gender", "Contact", "Address", "Admitted Date", "Disease")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    tree.pack(fill="both", expand=True)

    scroll_y = tk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll_y.set)
    scroll_y.pack(side="right", fill="y")

    btn_frame = tk.Frame(patient_win, bg="#f0f0f0")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Refresh List", width=20, command=view_patients, bg="#2196F3", fg="white").grid(row=0, column=0, padx=10)
    tk.Button(btn_frame, text="Delete Selected", width=20, command=delete_patient, bg="#f44336", fg="white").grid(row=0, column=1, padx=10)
    tk.Button(btn_frame, text="Clear Fields", width=20, command=clear_fields, bg="#9E9E9E", fg="white").grid(row=0, column=2, padx=10)

    view_patients()

show_login()
