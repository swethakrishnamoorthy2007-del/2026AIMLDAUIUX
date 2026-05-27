




# =========================================================
# RESTAURANT MANAGEMENT SYSTEM
# MAIN CODE APPLICATION
# =========================================================

from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from time import strftime
import mysql.connector

# =========================================================
# MYSQL CONNECTION
# =========================================================

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="539230",
    database="restaurant_db2"
)

mycursor = mydb.cursor()

# =========================================================
# LOGIN FUNCTION
# =========================================================

def login():

    username = username_entry.get()

    password = password_entry.get()

    if username == "admin" and password == "1234":

        login_window.destroy()

        open_main()

    else:

        messagebox.showerror(
            "Error",
            "Invalid Username or Password"
        )

# =========================================================
# MAIN APPLICATION
# =========================================================

def open_main():

    root = Tk()

    root.title("Restaurant Management System")

    root.geometry("1500x780")

    # =====================================================
    # MAIN BACKGROUND IMAGE
    # =====================================================

    bg_image = Image.open("restaurant_main.jpg")

    bg_image = bg_image.resize((1500, 780))

    bg_photo = ImageTk.PhotoImage(bg_image)

    bg_label = Label(root, image=bg_photo)

    bg_label.image = bg_photo

    bg_label.place(
        x=0,
        y=0,
        relwidth=1,
        relheight=1
    )

    # =====================================================
    # HEADER
    # =====================================================

    header = Frame(root, bg="#5D1F1F", height=80)

    header.pack(fill=X)

    Label(
        header,
        text="RESTAURANT MANAGEMENT SYSTEM",
        bg="#5D1F1F",
        fg="white",
        font=("Arial", 24, "bold")
    ).place(x=320, y=20)

    # =====================================================
    # DATE & TIME
    # =====================================================

    time_label = Label(
        header,
        bg="#5D1F1F",
        fg="yellow",
        font=("Arial", 12, "bold")
    )

    time_label.place(x=1080, y=10)

    def show_time():

        current = strftime("%d-%m-%Y | %H:%M:%S %p")

        time_label.config(text=current)

        time_label.after(1000, show_time)

    show_time()

    # =====================================================
    # LOGOUT BUTTON
    # =====================================================

    Button(
        header,
        text="LOGOUT",
        bg="red",
        fg="white",
        font=("Arial", 11, "bold"),
        width=10,
        command=root.destroy
    ).place(x=1290, y=10)

    # =====================================================
    # LEFT FRAME
    # =====================================================

    left_frame = Frame(root, bg="#4A0D4A")

    left_frame.place(x=0, y=80, width=240, height=700)

    # =====================================================
    # RIGHT FRAME
    # =====================================================

    right_frame = Frame(
        root,
        bg="#FFF8F0",
        bd=4,
        relief=RIDGE
    )

    right_frame.place(
        x=260,
        y=120,
        width=1080,
        height=600
    )

    # =====================================================
    # FORM FRAME
    # =====================================================

    form_frame = Frame(
        right_frame,
        bg="#FFF8F0"
    )

    form_frame.place(
        x=20,
        y=20,
        width=1020,
        height=200
    )

    # =====================================================
    # TABLE FRAME
    # =====================================================

    table_frame = Frame(
        right_frame,
        bd=3,
        relief=RIDGE
    )

    table_frame.place(
        x=20,
        y=340,
        width=1020,
        height=210
    )

    scroll_x = Scrollbar(
        table_frame,
        orient=HORIZONTAL
    )

    scroll_y = Scrollbar(
        table_frame,
        orient=VERTICAL
    )

    restaurant_table = ttk.Treeview(
        table_frame,
        xscrollcommand=scroll_x.set,
        yscrollcommand=scroll_y.set
    )

    scroll_x.pack(side=BOTTOM, fill=X)

    scroll_y.pack(side=RIGHT, fill=Y)

    scroll_x.config(command=restaurant_table.xview)

    scroll_y.config(command=restaurant_table.yview)

    restaurant_table.pack(fill=BOTH, expand=1)

    current_table = ""

    form_vars = []

    # =====================================================
    # SHOW TABLE
    # =====================================================

    def show_table(table_name):

        nonlocal current_table

        current_table = table_name

        for widget in form_frame.winfo_children():

            widget.destroy()

        restaurant_table.delete(*restaurant_table.get_children())

        form_vars.clear()

        mycursor.execute(f"SELECT * FROM {table_name}")

        rows = mycursor.fetchall()

        columns = [col[0] for col in mycursor.description]

        restaurant_table["columns"] = columns

        restaurant_table["show"] = "headings"

        for col in columns:

            restaurant_table.heading(col, text=col)

            restaurant_table.column(col, width=150)

        x = 20
        y = 20

        for col in columns:

            Label(
                form_frame,
                text=col,
                bg="#FFF8F0",
                fg="black",
                font=("Arial", 11, "bold")
            ).place(x=x, y=y)

            var = StringVar()

            form_vars.append(var)

            Entry(
                form_frame,
                textvariable=var,
                font=("Arial", 11)
            ).place(
                x=x,
                y=y+30,
                width=160,
                height=35
            )

            x += 180

            if x > 850:

                x = 20
                y += 90

        for row in rows:

            restaurant_table.insert("", END, values=row)

    # =====================================================
    # GET CURSOR
    # =====================================================

    def get_cursor(event):

        cursor_row = restaurant_table.focus()

        content = restaurant_table.item(cursor_row)

        row = content["values"]

        if row:

            for i in range(len(row)):

                form_vars[i].set(row[i])

    restaurant_table.bind("<ButtonRelease-1>", get_cursor)

    # =====================================================
    # ADD DATA
    # =====================================================

    def add_data():

        values = [var.get() for var in form_vars]

        query = f"""
        INSERT INTO {current_table}
        VALUES ({','.join(['%s'] * len(values))})
        """

        mycursor.execute(query, values)

        mydb.commit()

        messagebox.showinfo(
            "Success",
            "Data Added Successfully"
        )

        show_table(current_table)

    # =====================================================
    # UPDATE DATA
    # =====================================================

    def update_data():

        columns = restaurant_table["columns"]

        values = [var.get() for var in form_vars]

        update_query = ", ".join(
            [f"{col}=%s" for col in columns[1:]]
        )

        query = f"""
        UPDATE {current_table}
        SET {update_query}
        WHERE {columns[0]}=%s
        """

        final_values = values[1:] + [values[0]]

        mycursor.execute(query, final_values)

        mydb.commit()

        messagebox.showinfo(
            "Success",
            "Updated Successfully"
        )

        show_table(current_table)

    # =====================================================
    # DELETE DATA
    # =====================================================

    def delete_data():

        columns = restaurant_table["columns"]

        first_value = form_vars[0].get()

        query = f"""
        DELETE FROM {current_table}
        WHERE {columns[0]}=%s
        """

        mycursor.execute(query, (first_value,))

        mydb.commit()

        messagebox.showinfo(
            "Success",
            "Deleted Successfully"
        )

        show_table(current_table)

    # =====================================================
    # CLEAR
    # =====================================================

    def clear_data():

        for var in form_vars:

            var.set("")

    # =====================================================
    # BILL
    # =====================================================

    def generate_bill():

        selected = restaurant_table.focus()

        values = restaurant_table.item(selected, "values")

        if values:

            bill_text = ""

            for value in values:

                bill_text += str(value) + "\n"

            messagebox.showinfo(
                "Restaurant Bill",
                bill_text
            )

    # =====================================================
    # SAVE RECEIPT
    # =====================================================

    def save_bill():

        selected = restaurant_table.focus()

        values = restaurant_table.item(selected, "values")

        if values:

            bill_data = """
================================
      RESTAURANT BILL
================================

"""

            for value in values:

                bill_data += str(value) + "\n"

            bill_data += """

================================
Thank You Visit Again
================================
"""

            file = open("bill_receipt.txt", "w")

            file.write(bill_data)

            file.close()

            messagebox.showinfo(
                "Success",
                "Receipt Saved Successfully"
            )

        else:

            messagebox.showwarning(
                "Warning",
                "Please Select Data"
            )

    # =====================================================
    # FEEDBACK
    # =====================================================

    def feedback():

        feedback_window = Toplevel(root)

        feedback_window.title("Customer Feedback")

        feedback_window.geometry("450x400")

        feedback_window.config(bg="white")

        Label(
            feedback_window,
            text="Customer Feedback",
            bg="white",
            fg="black",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        customer_name = Entry(
            feedback_window,
            font=("Arial", 13),
            width=32
        )

        customer_name.pack(pady=10)

        feedback_text = Text(
            feedback_window,
            width=40,
            height=8,
            font=("Arial", 12)
        )

        feedback_text.pack(pady=10)

        def submit_feedback():

            name = customer_name.get()

            message = feedback_text.get(
                "1.0",
                END
            ).strip()

            if name == "" or message == "":

                messagebox.showwarning(
                    "Warning",
                    "Please Fill The Feedback"
                )

            else:

                messagebox.showinfo(
                    "Success",
                    "Feedback Submitted Successfully"
                )

                feedback_window.destroy()

        Button(
            feedback_window,
            text="SUBMIT",
            bg="green",
            fg="white",
            font=("Arial", 14, "bold"),
            width=18,
            height=2,
            command=submit_feedback
        ).pack(pady=15)

    # =====================================================
    # BUTTONS
    # =====================================================

    Button(
        right_frame,
        text="ADD",
        bg="#28A745",
        fg="white",
        font=("Arial", 12, "bold"),
        width=10,
        command=add_data
    ).place(x=20, y=260)

    Button(
        right_frame,
        text="UPDATE",
        bg="#FF8800",
        fg="white",
        font=("Arial", 12, "bold"),
        width=10,
        command=update_data
    ).place(x=160, y=260)

    Button(
        right_frame,
        text="DELETE",
        bg="#DC3545",
        fg="white",
        font=("Arial", 12, "bold"),
        width=10,
        command=delete_data
    ).place(x=300, y=260)

    Button(
        right_frame,
        text="CLEAR",
        bg="#7B1FA2",
        fg="white",
        font=("Arial", 12, "bold"),
        width=10,
        command=clear_data
    ).place(x=440, y=260)

    Button(
        right_frame,
        text="BILL",
        bg="#8E44AD",
        fg="white",
        font=("Arial", 12, "bold"),
        width=10,
        command=generate_bill
    ).place(x=580, y=260)

    Button(
        right_frame,
        text="SAVE RECEIPT",
        bg="darkgreen",
        fg="white",
        font=("Arial", 12, "bold"),
        width=14,
        command=save_bill
    ).place(x=720, y=260)

    Button(
        right_frame,
        text="FEEDBACK",
        bg="#F39C12",
        fg="white",
        font=("Arial", 12, "bold"),
        width=12,
        command=feedback
    ).place(x=910, y=260)

    # =====================================================
    # LEFT SIDE TABLES
    # =====================================================

    tables = [
        ("👥 Customers", "customers"),
        ("👨‍💼 Employees", "employees"),
        ("🍔 Menu", "menu"),
        ("📦 Orders", "orders"),
        ("📅 Reservations", "reservations"),
        ("🍟 Inventory", "inventory")
    ]

    for text, table in tables:

        Button(
            left_frame,
            text=text,
            bg="#4A0D4A",
            fg="white",
            activebackground="#6C3483",
            activeforeground="white",
            font=("Arial", 13, "bold"),
            bd=0,
            anchor="w",
            padx=20,
            pady=12,
            command=lambda t=table: show_table(t)
        ).pack(fill=X)

    show_table("customers")

    root.mainloop()

# =========================================================
# LOGIN WINDOW
# =========================================================

login_window = Tk()

login_window.title("Restaurant Login")

login_window.geometry("700x500")

# =====================================================
# LOGIN BACKGROUND IMAGE
# =====================================================

login_bg = Image.open("bts_login.jpg")

login_bg = login_bg.resize((700, 500))

login_photo = ImageTk.PhotoImage(login_bg)

login_label = Label(
    login_window,
    image=login_photo
)

login_label.place(
    x=0,
    y=0,
    relwidth=1,
    relheight=1
)

# =====================================================
# LOGIN FRAME
# =====================================================

login_frame = Frame(
    login_window,
    bg="#4B2E2E",
    bd=4,
    relief=RIDGE
)

login_frame.place(
    x=180,
    y=140,
    width=340,
    height=250
)

Label(
    login_frame,
    text="LOGIN",
    bg="#4B2E2E",
    fg="#FFD700",
    font=("Arial", 24, "bold")
).pack(pady=10)

Label(
    login_frame,
    text="Username",
    bg="#4B2E2E",
    fg="lightgray"
).place(x=40, y=60)

username_entry = Entry(
    login_frame,
    font=("Arial", 12)
)

username_entry.place(
    x=40,
    y=80,
    width=250,
    height=35
)

Label(
    login_frame,
    text="Password",
    bg="#4B2E2E",
    fg="lightgray"
).place(x=40, y=125)

password_entry = Entry(
    login_frame,
    font=("Arial", 12),
    show="*"
)

password_entry.place(
    x=40,
    y=145,
    width=250,
    height=35
)

Button(
    login_frame,
    text="LOGIN",
    bg="#FFD700",
    fg="black",
    font=("Arial", 14, "bold"),
    width=18,
    command=login
).place(x=40, y=195)

login_window.mainloop()