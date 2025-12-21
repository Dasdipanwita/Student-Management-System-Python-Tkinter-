from tkinter import *
from tkinter import ttk, messagebox, filedialog
import re
import csv
import os
from PIL import Image, ImageTk
import mysql.connector

class Student:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x870+0+0")
        self.root.title("STUDENT MANAGEMENT SYSTEM")

        # Variables
        self.var_dep = StringVar()
        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_semester = StringVar()
        self.va_std_id = StringVar()
        self.var_std_name = StringVar()
        self.var_div = StringVar()
        self.var_roll = StringVar()
        self.var_gender = StringVar()
        self.var_dob = StringVar()
        self.var_email = StringVar()
        self.var_phone = StringVar()
        self.var_address = StringVar()
        self.var_teacher = StringVar()

        # Load and resize images
        img_1 = Image.open(r"college_images/7th.png").resize((540, 160), Image.LANCZOS)
        img_2 = Image.open("college_images/6th.png").resize((540, 160), Image.LANCZOS)
        img_3 = Image.open("college_images/5th.png").resize((540, 160), Image.LANCZOS)
        img_4 = Image.open("college_images/university.png").resize((1530, 720), Image.LANCZOS)

        # Convert images to PhotoImage objects
        self.photoimg_1 = ImageTk.PhotoImage(img_1)
        self.photoimg_2 = ImageTk.PhotoImage(img_2)
        self.photoimg_3 = ImageTk.PhotoImage(img_3)
        self.photoimg_4 = ImageTk.PhotoImage(img_4)

        # Create and place buttons and labels
        self.btn_1 = Button(self.root, image=self.photoimg_1, cursor="hand2")
        self.btn_1.place(x=0, y=0, width=540, height=160)

        self.btn_2 = Button(self.root, image=self.photoimg_2, cursor="hand2")
        self.btn_2.place(x=540, y=0, width=540, height=160)

        self.btn_3 = Button(self.root, image=self.photoimg_3, cursor="hand2")
        self.btn_3.place(x=1000, y=0, width=540, height=160)

        bg_lbl = Label(self.root, image=self.photoimg_4, bd=0)
        bg_lbl.place(x=0, y=150, width=1530, height=720)

        lbl_title = Label(bg_lbl, text="STUDENT MANAGEMENT SYSTEM", font=("times new roman", 37, "bold"), fg="blue", bg="white")
        lbl_title.place(x=0, y=0, width=1530, height=50)

        Manage_frame = Frame(bg_lbl, bd=2, relief=RIDGE, bg="white")
        Manage_frame.place(x=15, y=55, width=1500, height=560)

        DataLeftFrame = LabelFrame(Manage_frame, bd=4, relief=RIDGE, padx=2, text="Student Information", font=("times new roman", 12, "bold"), fg="red", bg="white")
        DataLeftFrame.place(x=10, y=10, width=660, height=540)

        img_5 = Image.open("college_images/3rd.png").resize((650, 120), Image.LANCZOS)
        self.photoimg_5 = ImageTk.PhotoImage(img_5)

        my_img = Label(DataLeftFrame, image=self.photoimg_5, bd=2, relief=RIDGE)
        my_img.place(x=0, y=0, width=650, height=120)

        std_lbl_info_frame = LabelFrame(DataLeftFrame, bd=4, relief=RIDGE, padx=2, text="Current Course Information", font=("times new roman", 12, "bold"), fg="red", bg="white")
        std_lbl_info_frame.place(x=0, y=120, width=650, height=115)

        lbl_dep = Label(std_lbl_info_frame, text="Department", font=("arial", 12, "bold"), bg="white")
        lbl_dep.grid(row=0, column=0, padx=2, pady=10, sticky=W)

        combo_dep = ttk.Combobox(std_lbl_info_frame, textvariable=self.var_dep, font=("arial", 12, "bold"), width=17, state="readonly")
        combo_dep["values"] = ("Select Department", "CSE", "IT", "AIML", "ECE", "CE", "ME")
        combo_dep.current(0)
        combo_dep.grid(row=0, column=1, padx=2, pady=10, sticky=W)

        course_std = Label(std_lbl_info_frame, font=("arial", 12, "bold"), text="Courses:", bg="white")
        course_std.grid(row=0, column=2, padx=2, pady=10, sticky=W)

        com_txtcourse_std = ttk.Combobox(std_lbl_info_frame, textvariable=self.var_course, state="readonly", font=("arial", 12, "bold"), width=17)
        com_txtcourse_std['values'] = ("Select Course", "FE", "SE", "TE", "BE")
        com_txtcourse_std.current(0)
        com_txtcourse_std.grid(row=0, column=3, sticky=W, padx=2, pady=10)

        current_year = Label(std_lbl_info_frame, font=("arial", 12, "bold"), text="Year:", bg="white")
        current_year.grid(row=1, column=0, sticky=W, padx=2, pady=10)

        com_txt_current_year = ttk.Combobox(std_lbl_info_frame, textvariable=self.var_year, state="readonly", font=("arial", 12, "bold"), width=17)
        com_txt_current_year['values'] = ("Select Year", "2020-2021", "2021-2022", "2022-2023", "2023-2024")
        com_txt_current_year.current(0)
        com_txt_current_year.grid(row=1, column=1, sticky=W, padx=2)

        label_Semester = Label(std_lbl_info_frame, font=("arial", 12, "bold"), text="Semester:", bg="white")
        label_Semester.grid(row=1, column=2, sticky=W, padx=2, pady=10)
        comSemester = ttk.Combobox(std_lbl_info_frame, textvariable=self.var_semester, state="readonly", font=("arial", 12, "bold"), width=17)
        comSemester['values'] = ("Select Semester", "Semester-1", "Semester-2")
        comSemester.current(0)
        comSemester.grid(row=1, column=3, sticky=W, padx=2, pady=10)

        std_lbl_class_frame = LabelFrame(DataLeftFrame, bd=4, relief=RIDGE, padx=2, text="Class Course Information", font=("times new roman", 12, "bold"), fg="red", bg="white")
        std_lbl_class_frame.place(x=0, y=235, width=650, height=250)

        lbl_id = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="StudentID:", bg="white")
        lbl_id.grid(row=0, column=0, sticky=W, padx=2, pady=7)

        id_entry = ttk.Entry(std_lbl_class_frame, textvariable=self.va_std_id, font=("arial", 11, "bold"), width=22)
        id_entry.grid(row=0, column=1, sticky=W, padx=2, pady=7)

        lbl_Name = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Student Name:", bg="white")
        lbl_Name.grid(row=0, column=2, sticky=W, padx=2, pady=7)

        txt_name = ttk.Entry(std_lbl_class_frame, textvariable=self.var_std_name, width=22, font=("arial", 11, "bold"))
        txt_name.grid(row=0, column=3, padx=2, pady=7)

        lbl_div = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Class Division:", bg="white")
        lbl_div.grid(row=1, column=0, sticky=W, padx=2, pady=7)

        com_txt_div = ttk.Combobox(std_lbl_class_frame, textvariable=self.var_div, state="readonly", font=("arial", 12, "bold"), width=18)
        com_txt_div['values'] = ("Select Division", "A", "B", "C")
        com_txt_div.current(0)
        com_txt_div.grid(row=1, column=1, sticky=W, padx=2, pady=7)

        lbl_roll = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Roll No:", bg="white")
        lbl_roll.grid(row=1, column=2, sticky=W, padx=2, pady=7)

        txt_roll = ttk.Entry(std_lbl_class_frame, textvariable=self.var_roll, width=22, font=("arial", 11, "bold"))
        txt_roll.grid(row=1, column=3, padx=2, pady=7)

        lbl_gender = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Gender:", bg="white")
        lbl_gender.grid(row=2, column=0, sticky=W, padx=2, pady=7)

        com_txt_gender = ttk.Combobox(std_lbl_class_frame, textvariable=self.var_gender, state="readonly", font=("arial", 12, "bold"), width=18)
        com_txt_gender['values'] = ("Male", "Female", "Other")
        com_txt_gender.current(0)
        com_txt_gender.grid(row=2, column=1, sticky=W, padx=2, pady=7)

        lbl_dob = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="DOB:", bg="white")
        lbl_dob.grid(row=2, column=2, sticky=W, padx=2, pady=7)

        txt_dob = ttk.Entry(std_lbl_class_frame, textvariable=self.var_dob, width=22, font=("arial", 11, "bold"))
        txt_dob.grid(row=2, column=3, padx=2, pady=7)

        lbl_email = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Email:", bg="white")
        lbl_email.grid(row=3, column=0, sticky=W, padx=2, pady=7)

        txt_email = ttk.Entry(std_lbl_class_frame, textvariable=self.var_email, width=22, font=("arial", 11, "bold"))
        txt_email.grid(row=3, column=1, padx=2, pady=7)

        lbl_phone = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Phone No:", bg="white")
        lbl_phone.grid(row=3, column=2, sticky=W, padx=2, pady=7)

        txt_phone = ttk.Entry(std_lbl_class_frame, textvariable=self.var_phone, width=22, font=("arial", 11, "bold"))
        txt_phone.grid(row=3, column=3, padx=2, pady=7)

        lbl_adderss = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Address:", bg="white")
        lbl_adderss.grid(row=4, column=0, sticky=W, padx=2, pady=7)

        txt_adderss = ttk.Entry(std_lbl_class_frame, textvariable=self.var_address, width=22, font=("arial", 11, "bold"))
        txt_adderss.grid(row=4, column=1, padx=2, pady=7)

        lbl_teacher = Label(std_lbl_class_frame, font=("arial", 11, "bold"), text="Teacher Name:", bg="white")
        lbl_teacher.grid(row=4, column=2, sticky=W, padx=2, pady=7)

        txt_teacher = ttk.Entry(std_lbl_class_frame, textvariable=self.var_teacher, width=22, font=("arial", 11, "bold"))
        txt_teacher.grid(row=4, column=3, padx=2, pady=7)

        btn_frame = Frame(DataLeftFrame, bd=2, relief=RIDGE, bg="white")
        btn_frame.place(x=0, y=485, width=650, height=38)

        btn_Add = Button(btn_frame, text="Save", command=self.add_data, font=("arial", 11, "bold"), width=17, bg="blue", fg="white")
        btn_Add.grid(row=0, column=0, padx=1)

        btn_update = Button(btn_frame, text="Update", command=self.update_data, font=("arial", 11, "bold"), width=17, bg="blue", fg="white")
        btn_update.grid(row=0, column=1, padx=1)

        btn_delete = Button(btn_frame, text="Delete", command=self.delete_data, font=("arial", 11, "bold"), width=17, bg="blue", fg="white")
        btn_delete.grid(row=0, column=2, padx=1)

        btn_reset = Button(btn_frame, text="Reset", command=self.reset_data, font=("arial", 11, "bold"), width=17, bg="blue", fg="white")
        btn_reset.grid(row=0, column=3, padx=1)

        DataRightFrame = LabelFrame(Manage_frame, bd=4, relief=RIDGE, padx=2, text="Student Information", font=("times new roman", 12, "bold"), fg="red", bg="white")
        DataRightFrame.place(x=680, y=10, width=800, height=540)

        img_6 = Image.open("college_images/6th.png").resize((780, 200), Image.LANCZOS)
        self.photoimg_6 = ImageTk.PhotoImage(img_6)

        my_img = Label(DataRightFrame, image=self.photoimg_6, bd=2, relief=RIDGE)
        my_img.place(x=0, y=0, width=790, height=200)

        Search_Frame = LabelFrame(DataRightFrame, bd=4, relief=RIDGE, padx=2, text="Search Student Information", font=("times new roman", 12, "bold"), fg="red", bg="white")
        Search_Frame.place(x=0, y=200, width=790, height=60)

        search_by = Label(Search_Frame, font=("arial", 11, "bold"), text="Search By:", fg="white", bg="red")
        search_by.grid(row=0, column=0, sticky=W, padx=5)

        self.var_com_search = StringVar()

        com_txt_search = ttk.Combobox(Search_Frame, textvariable=self.var_com_search, state="readonly", font=("arial", 12, "bold"), width=18)
        # **** THIS IS THE CORRECTED LINE ****
        com_txt_search['values'] = ("Select Option", "Roll", "Phone", "StudentID")
        com_txt_search.current(0)
        com_txt_search.grid(row=0, column=1, sticky=W, padx=5)

        self.var_search = StringVar()

        txt_search = ttk.Entry(Search_Frame, textvariable=self.var_search, width=22, font=("arial", 11, "bold"))
        txt_search.grid(row=0, column=2, padx=5)

        btn_search = Button(Search_Frame, command=self.search_data, text="Search", font=("arial", 11, "bold"), width=14, bg="blue", fg="white")
        btn_search.grid(row=0, column=3, padx=5)

        btn_ShowAll = Button(Search_Frame, command=self.fetch_data, text="Show All", font=("arial", 11, "bold"), width=14, bg="blue", fg="white")
        btn_ShowAll.grid(row=0, column=4, padx=5)

        table_frame = Frame(DataRightFrame, bd=4, relief=RIDGE)
        table_frame.place(x=0, y=260, width=790, height=250)

        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)

        self.student_table = ttk.Treeview(table_frame, column=("dep", "course", "year", "semester", "id", "name", "div", "roll", "gender", "dob", "email", "phone", "address", "teacher"), xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)

        scroll_x.config(command=self.student_table.xview)
        scroll_y.config(command=self.student_table.yview)

        self.student_table.heading("dep", text="Department")
        self.student_table.heading("course", text="Course")
        self.student_table.heading("year", text="Year")
        self.student_table.heading("semester", text="Semester")
        self.student_table.heading("id", text="StudentID")
        self.student_table.heading("name", text="Student Name")
        self.student_table.heading("div", text="Class Div")
        self.student_table.heading("roll", text="Roll No")
        self.student_table.heading("gender", text="Gender")
        self.student_table.heading("dob", text="DOB")
        self.student_table.heading("email", text="Email")
        self.student_table.heading("phone", text="Phone No")
        self.student_table.heading("address", text="Address")
        self.student_table.heading("teacher", text="Teacher Name")
        self.student_table["show"] = "headings"
        self.student_table.column("dep", width=100)
        self.student_table.column("course", width=100)
        self.student_table.column("year", width=100)
        self.student_table.column("semester", width=100)
        self.student_table.column("id", width=100)
        self.student_table.column("name", width=100)
        self.student_table.column("div", width=100)
        self.student_table.column("roll", width=100)
        self.student_table.column("gender", width=100)
        self.student_table.column("dob", width=100)
        self.student_table.column("email", width=100)
        self.student_table.column("phone", width=100)
        self.student_table.column("address", width=100)
        self.student_table.column("teacher", width=100)

        self.student_table.pack(fill=BOTH, expand=1)
        self.student_table.bind("<ButtonRelease>", self.get_cursor)
        # Action buttons: Import/Export CSV, Generate PDF report
        action_frame = Frame(DataRightFrame, bd=2, relief=RIDGE, bg="white")
        action_frame.place(x=0, y=510, width=790, height=30)

        btn_import = Button(action_frame, text="Import CSV", command=self.import_csv, font=("arial", 10, "bold"), bg="green", fg="white")
        btn_import.grid(row=0, column=0, padx=5)

        btn_export = Button(action_frame, text="Export CSV", command=self.export_csv, font=("arial", 10, "bold"), bg="green", fg="white")
        btn_export.grid(row=0, column=1, padx=5)

        btn_pdf = Button(action_frame, text="Generate PDF", command=self.generate_pdf, font=("arial", 10, "bold"), bg="green", fg="white")
        btn_pdf.grid(row=0, column=2, padx=5)
        self.fetch_data()

    def add_data(self):
        valid, msg = self.validate_inputs()
        if not valid:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        try:
            conn = mysql.connector.connect(host="localhost", user="root", password="Dipa#123", database="mydata")
            my_cursor = conn.cursor()
            my_cursor.execute("INSERT INTO student VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)", (
                self.var_dep.get(),
                self.var_course.get(),
                self.var_year.get(),
                self.var_semester.get(),
                self.va_std_id.get(),
                self.var_std_name.get(),
                self.var_div.get(),
                self.var_roll.get(),
                self.var_gender.get(),
                self.var_dob.get(),
                self.var_email.get(),
                self.var_phone.get(),
                self.var_address.get(),
                self.var_teacher.get()
            ))

            conn.commit()
            self.fetch_data()
            conn.close()
            messagebox.showinfo("Success", "Student has been added!", parent=self.root)
        except Exception as es:
            messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    def fetch_data(self):
        try:
            conn = mysql.connector.connect(host="localhost", user="root", password="Dipa#123", database="mydata")
            my_cursor = conn.cursor()
            my_cursor.execute("SELECT * FROM student")
            data = my_cursor.fetchall()

            if len(data) != 0:
                self.student_table.delete(*self.student_table.get_children())
                for i in data:
                    self.student_table.insert("", END, values=i)
                conn.commit()
            conn.close()
        except Exception as es:
            messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    def get_cursor(self, event=""):
        cursor_row = self.student_table.focus()
        content = self.student_table.item(cursor_row)
        data = content["values"]

        self.var_dep.set(data[0])
        self.var_course.set(data[1])
        self.var_year.set(data[2])
        self.var_semester.set(data[3])
        self.va_std_id.set(data[4])
        self.var_std_name.set(data[5])
        self.var_div.set(data[6])
        self.var_roll.set(data[7])
        self.var_gender.set(data[8])
        self.var_dob.set(data[9])
        self.var_email.set(data[10])
        self.var_phone.set(data[11])
        self.var_address.set(data[12])
        self.var_teacher.set(data[13])

    def update_data(self):
        valid, msg = self.validate_inputs()
        if not valid:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        try:
            update = messagebox.askyesno("Update", "Are you sure you want to update this student's data?", parent=self.root)
            if update > 0:
                conn = mysql.connector.connect(host="localhost", user="root", password="Dipa#123", database="mydata")
                my_cursor = conn.cursor()
                # **** THIS IS THE CORRECTED LINE ****
                my_cursor.execute("UPDATE student SET Dep=%s, Course=%s, Year=%s, Semester=%s, Name=%s, Division=%s, Roll=%s, Gender=%s, Dob=%s, Email=%s, Phone=%s, Address=%s, Teacher=%s WHERE StudentID=%s", (
                    self.var_dep.get(),
                    self.var_course.get(),
                    self.var_year.get(),
                    self.var_semester.get(),
                    self.var_std_name.get(),
                    self.var_div.get(),
                    self.var_roll.get(),
                    self.var_gender.get(),
                    self.var_dob.get(),
                    self.var_email.get(),
                    self.var_phone.get(),
                    self.var_address.get(),
                    self.var_teacher.get(),
                    self.va_std_id.get()
                ))
            else:
                if not update:
                    return

            conn.commit()
            self.fetch_data()
            conn.close()
            messagebox.showinfo("Success", "Student successfully updated", parent=self.root)

        except Exception as es:
            messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    def delete_data(self):
        if self.va_std_id.get() == "":
            messagebox.showerror("Error", "All Fields Are Required")
        else:
            try:
                delete = messagebox.askyesno("Delete", "Are you sure you want to delete this student?", parent=self.root)
                if delete > 0:
                    conn = mysql.connector.connect(host="localhost", user="root", password="Dipa#123", database="mydata")
                    my_cursor = conn.cursor()
                    # **** THIS IS THE CORRECTED LINE ****
                    sql = "DELETE FROM student WHERE StudentID=%s"
                    value = (self.va_std_id.get(),)
                    my_cursor.execute(sql, value)
                else:
                    if not delete:
                        return
                
                conn.commit()
                self.fetch_data()
                conn.close()
                messagebox.showinfo("Delete", "Student data has been deleted.", parent=self.root)

            except Exception as es:
                messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    def reset_data(self):
        self.var_dep.set("Select Department")
        self.var_course.set("Select Course")
        self.var_year.set("Select Year")
        self.var_semester.set("Select Semester")
        self.va_std_id.set("")
        self.var_std_name.set("")
        self.var_div.set("Select Division")
        self.var_roll.set("")
        self.var_gender.set("Male")
        self.var_dob.set("")
        self.var_email.set("")
        self.var_phone.set("")
        self.var_address.set("")
        self.var_teacher.set("")

    def validate_inputs(self):
        # Basic required-fields check
        if (self.var_dep.get() == "Select Department" or self.var_course.get() == "Select Course" or
            self.var_year.get() == "Select Year" or self.var_semester.get() == "Select Semester" or
            self.va_std_id.get() == "" or self.var_div.get() == "Select Division" or self.var_email.get() == ""):
            return False, "All fields are required."

        # Email format
        email = self.var_email.get().strip()
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return False, "Invalid email format."

        # Phone format: digits, optional leading +, 7-15 digits
        phone = self.var_phone.get().strip()
        if phone and not re.match(r"^\+?\d{7,15}$", phone):
            return False, "Invalid phone number. Use 7-15 digits, optional leading +."

        return True, ""

    def export_csv(self):
        try:
            if not self.student_table.get_children():
                messagebox.showwarning("Warning", "No data to export.", parent=self.root)
                return
            file = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')])
            if not file:
                return
            with open(file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                header = ["Department", "Course", "Year", "Semester", "StudentID", "Student Name", "Class Div", "Roll No", "Gender", "DOB", "Email", "Phone No", "Address", "Teacher Name"]
                writer.writerow(header)
                for row_id in self.student_table.get_children():
                    row = self.student_table.item(row_id)['values']
                    writer.writerow(row)
            messagebox.showinfo("Success", "Data exported successfully.", parent=self.root)
        except Exception as es:
            messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    def import_csv(self):
        try:
            file = filedialog.askopenfilename(filetypes=[('CSV', '*.csv')])
            if not file:
                return
            with open(file, newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                header = next(reader, None)
                conn = mysql.connector.connect(host="localhost", user="root", password="Dipa#123", database="mydata")
                cursor = conn.cursor()
                for row in reader:
                    if not row:
                        continue
                    # Expecting 14 columns matching the table
                    if len(row) < 14:
                        continue
                    cursor.execute(
                        "REPLACE INTO student (Dep, Course, Year, Semester, StudentID, Name, Division, Roll, Gender, Dob, Email, Phone, Address, Teacher) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        tuple(row[:14])
                    )
                conn.commit()
                cursor.close()
                conn.close()
            self.fetch_data()
            messagebox.showinfo("Success", "CSV imported successfully.", parent=self.root)
        except Exception as es:
            messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    def generate_pdf(self):
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
            from reportlab.lib import colors
        except Exception:
            messagebox.showerror("Error", "reportlab is required to generate PDFs. Install with: python -m pip install reportlab", parent=self.root)
            return

        try:
            file = filedialog.asksaveasfilename(defaultextension='.pdf', filetypes=[('PDF', '*.pdf')])
            if not file:
                return
            data = [["Department", "Course", "Year", "Semester", "StudentID", "Student Name", "Class Div", "Roll No", "Gender", "DOB", "Email", "Phone No", "Address", "Teacher Name"]]
            for row_id in self.student_table.get_children():
                row = self.student_table.item(row_id)['values']
                data.append([str(x) for x in row])

            doc = SimpleDocTemplate(file, pagesize=letter)
            table = Table(data, repeatRows=1)
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('GRID', (0, 0), (-1, -1), 0.25, colors.black),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold')
            ])
            table.setStyle(style)
            elems = [table]
            doc.build(elems)
            messagebox.showinfo("Success", "PDF report generated successfully.", parent=self.root)
        except Exception as es:
            messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)

    def search_data(self):
        if self.var_com_search.get() == "Select Option" or self.var_search.get() == "":
            messagebox.showerror("Error", "Please select an option and enter a search value.")
        else:
            try:
                conn = mysql.connector.connect(host="localhost", user="root", password="Dipa#123", database="mydata")
                my_cursor = conn.cursor()
                my_cursor.execute("SELECT * FROM student WHERE " + str(self.var_com_search.get()) + " LIKE %s", ("%" + str(self.var_search.get()) + "%",))
                data = my_cursor.fetchall()
                if len(data) != 0:
                    self.student_table.delete(*self.student_table.get_children())
                    for i in data:
                        self.student_table.insert("", END, values=i)
                    conn.commit()
                else:
                     messagebox.showinfo("Info", "No matching records found.", parent=self.root)
                conn.close()

            except Exception as es:
                messagebox.showerror("Error", f"Due To: {str(es)}", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = Student(root)
    root.mainloop()