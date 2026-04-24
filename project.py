import tkinter as tk
from tkinter import messagebox, ttk
import json
from datetime import datetime
import os


class SmartAccommodationSolution:
    def __init__(self, root):
        self.root = root
        self.root.title("HostLink: Smart Accommodation Solution")
        self.root.geometry("1200x700")


        # --- Data Persistence ---
        self.data_file = "hotel_records.json"
        self.rooms_data = self.load_data()


        # --- UI Styling ---
        style = ttk.Style()
        style.configure("Treeview", rowheight=30, font=('Arial', 10))
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))


        # --- Main Layout ---
        self.tabs = ttk.Notebook(root)
        self.tabs.pack(expand=1, fill="both")


        self.setup_booking_tab()
        self.setup_food_tab()
        self.setup_records_tab()
        
        # Initial log load
        self.log_event("System initialized and data loaded.")


    def load_data(self):
        """Loads data from JSON or creates a new set of rooms."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    return json.load(f)
            except:
                pass


        # Default rooms (101 to 120)
        rooms = {}
        for i in range(101, 121):
            r_type = "Suite" if i > 115 else "Double" if i > 110 else "Single"
            price = 20000 if r_type == "Suite" else 12000 if r_type == "Double" else 5000
            rooms[str(i)] = {
                "status": "Available",
                "guest": "",
                "type": r_type,
                "price": price,
                "food_bill": 0,
                "check_in": "",
                "phone": "",
                "cust_id": ""
            }
        return rooms


    def save_data(self):
        with open(self.data_file, "w") as f:
            json.dump(self.rooms_data, f, indent=4)


    # --- TAB 1: BOOKING & DASHBOARD ---
    def setup_booking_tab(self):
        tab1 = ttk.Frame(self.tabs)
        self.tabs.add(tab1, text="🏨 Room Booking & Dashboard")


        # Left Side: Booking Form
        form_frame = tk.LabelFrame(tab1, text=" Guest Registration ", padx=15, pady=15, font=('Arial', 10, 'bold'))
        form_frame.pack(side="left", fill="y", padx=20, pady=20)


        tk.Label(form_frame, text="Customer Name:").pack(anchor="w")
        self.name_ent = tk.Entry(form_frame, font=('Arial', 11))
        self.name_ent.pack(fill="x", pady=5)


        tk.Label(form_frame, text="Customer ID:").pack(anchor="w")
        self.cust_id_ent = tk.Entry(form_frame, font=('Arial', 11))
        self.cust_id_ent.pack(fill="x", pady=5)


        tk.Label(form_frame, text="Phone Number:").pack(anchor="w")
        self.phone_ent = tk.Entry(form_frame, font=('Arial', 11))
        self.phone_ent.pack(fill="x", pady=5)


        tk.Label(form_frame, text="Room Number (101-120):").pack(anchor="w")
        self.room_ent = tk.Entry(form_frame, font=('Arial', 11))
        self.room_ent.pack(fill="x", pady=5)


        tk.Button(form_frame, text="BOOK ROOM", bg="#2ecc71", fg="white", font=('Arial', 10, 'bold'),
                  command=self.book_room, height=2).pack(fill="x", pady=15)


        tk.Button(form_frame, text="CHECK OUT", bg="#e74c3c", fg="white", font=('Arial', 10, 'bold'),
                  command=self.checkout_room, height=2).pack(fill="x")


        # Right Side: Visual Dashboard
        status_frame = tk.LabelFrame(tab1, text=" Current Room Status ", padx=10, pady=10, font=('Arial', 10, 'bold'))
        status_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)


        cols = ("Room #", "Type", "Price (BDT)", "Status", "Guest Name")
        self.tree = ttk.Treeview(status_frame, columns=cols, show="headings")


        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")


        self.tree.pack(fill="both", expand=True)
        self.update_tree()


    def update_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r_num in sorted(self.rooms_data.keys(), key=int):
            info = self.rooms_data[r_num]
            self.tree.insert("", "end", values=(r_num, info['type'], info['price'], info['status'], info['guest']))


    # --- TAB 2: RESTAURANT & BILLING ---
    def setup_food_tab(self):
        tab2 = ttk.Frame(self.tabs)
        self.tabs.add(tab2, text="🍽️ Restaurant & Billing")


        top_frame = tk.Frame(tab2, pady=20)
        top_frame.pack()


        tk.Label(top_frame, text="Enter Room Number:", font=('Arial', 12, 'bold')).pack(side="left", padx=10)
        self.food_room_ent = tk.Entry(top_frame, font=('Arial', 12), width=10)
        self.food_room_ent.pack(side="left")


        menu_frame = tk.LabelFrame(tab2, text=" Select Items ", padx=20, pady=20)
        menu_frame.pack(pady=10)


        menu = {"Burger": 150, "Pizza": 650, "Coffee": 150, "Club Sandwich": 180, "Pasta": 350}
        for item, price in menu.items():
            btn = tk.Button(menu_frame, text=f"{item}\n{price} BDT", width=12, height=3,
                            command=lambda i=item, p=price: self.add_food(i, p))
            btn.pack(side="left", padx=10)


        self.bill_area = tk.Text(tab2, height=15, width=60, font=('Courier New', 10), bg="#f8f9fa")
        self.bill_area.pack(pady=20)


        tk.Button(tab2, text="GENERATE FINAL BILL", bg="#3498db", fg="white", font=('Arial', 12, 'bold'),
                  padx=30, pady=10, command=self.generate_bill).pack()


    # --- TAB 3: HISTORY LOG ---
    def setup_records_tab(self):
        tab3 = ttk.Frame(self.tabs)
        self.tabs.add(tab3, text="📊 History Log")
        self.log_area = tk.Text(tab3, state="disabled", font=('Consolas', 10), bg="#2c3e50", fg="#ecf0f1")
        self.log_area.pack(fill="both", expand=True, padx=20, pady=20)


    def log_event(self, message):
        """Helper to write to the History Log tab."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_area.config(state="normal")
        self.log_area.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_area.config(state="disabled")
        self.log_area.see(tk.END)


    # --- LOGIC ---
    def book_room(self):
        name = self.name_ent.get()
        r_num = self.room_ent.get()
        if r_num in self.rooms_data:
            if self.rooms_data[r_num]['status'] == "Available":
                if not name:
                    messagebox.showerror("Error", "Customer Name is required!")
                    return
                self.rooms_data[r_num].update({
                    "status": "Occupied",
                    "guest": name,
                    "cust_id": self.cust_id_ent.get(),
                    "phone": self.phone_ent.get(),
                    "check_in": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                self.save_data()
                self.update_tree()
                self.log_event(f"BOOKING: Room {r_num} assigned to {name}")
                messagebox.showinfo("Success", f"Room {r_num} successfully booked for {name}")
                # Clear entries
                self.name_ent.delete(0, tk.END)
                self.room_ent.delete(0, tk.END)
            else:
                messagebox.showwarning("Busy", "Room is already occupied!")
        else:
            messagebox.showerror("Error", "Invalid Room Number! Please use 101-120.")


    def add_food(self, item, price):
        r_num = self.food_room_ent.get()
        if r_num in self.rooms_data and self.rooms_data[r_num]['status'] == "Occupied":
            self.rooms_data[r_num]['food_bill'] += price
            self.save_data()
            self.log_event(f"FOOD: {item} added to Room {r_num} ({price} BDT)")
            messagebox.showinfo("Order Added", f"Added {item} ({price} BDT) to Room {r_num}")
        else:
            messagebox.showerror("Error", "Enter an Occupied Room Number to order food.")


    def generate_bill(self):
        r_num = self.food_room_ent.get()
        if r_num in self.rooms_data and self.rooms_data[r_num]['status'] == "Occupied":
            info = self.rooms_data[r_num]
            total = info['price'] + info['food_bill']


            self.bill_area.delete(1.0, tk.END)
            bill = (f"{'=' * 40}\n"
                    f"{'HOSTLINK SMART ACCOMMODATION':^40}\n"
                    f"{'FINAL INVOICE':^40}\n"
                    f"{'=' * 40}\n"
                    f"Room Number: {r_num}\n"
                    f"Guest Name:  {info['guest']}\n"
                    f"Check-in:    {info['check_in']}\n"
                    f"{'-' * 40}\n"
                    f"Room Charge: {info['price']:>15} BDT\n"
                    f"Food Bill:   {info['food_bill']:>15} BDT\n"
                    f"{'-' * 40}\n"
                    f"TOTAL DUE:   {total:>15} BDT\n"
                    f"{'=' * 40}\n"
                    f"Thank you for staying with us!")
            self.bill_area.insert(tk.END, bill)
        else:
            messagebox.showerror("Error", "Room is empty or invalid.")


    def checkout_room(self):
        r_num = self.room_ent.get()
        if r_num in self.rooms_data and self.rooms_data[r_num]['status'] == "Occupied":
            guest_name = self.rooms_data[r_num]['guest']
            if messagebox.askyesno("Confirm", f"Check out Room {r_num} ({guest_name})?"):
                self.rooms_data[r_num].update({
                    "status": "Available", 
                    "guest": "", 
                    "food_bill": 0, 
                    "check_in": "",
                    "phone": "",
                    "cust_id": ""
                })
                self.save_data()
                self.update_tree()
                self.log_event(f"CHECKOUT: Room {r_num} is now Available.")
                messagebox.showinfo("Checked Out", "Room is now available.")
                self.room_ent.delete(0, tk.END)
        else:
            messagebox.showerror("Error", "Room is already empty or invalid.")




if __name__ == "__main__":
    root = tk.Tk()
    app = SmartAccommodationSolution(root)
    root.mainloop()