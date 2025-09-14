import tkinter as tk
from tkinter import messagebox, filedialog
import heapq
import csv

class BusReservationSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Bus Seat Allocation System")
        self.root.geometry("1000x800")

        # ================== DATA STRUCTURES ==================
        self.rows = 5
        self.cols = 4
        self.total_seats = self.rows * self.cols
        self.available_seats = self.total_seats

        self.seats = {}          # seat_num -> Button
        self.allocated = {}      # seat_num -> passenger info
        self.waiting_list = []   # queue
        self.priority_queue = [] # (priority, counter, passenger)
        self.cancel_stack = []   # stack for cancelled seats
        self.counter = 0

        # ================== GUI ==================
        self.create_seat_grid()
        self.create_passenger_form()
        self.create_reports()
        self.create_search_section()
        self.create_stack_section()
        self.create_export_admin_section()

    def create_seat_grid(self):
        self.seat_frame = tk.Frame(self.root)
        self.seat_frame.pack(pady=20)

        for r in range(self.rows):
            for c in range(self.cols):
                seat_num = f"{r+1}{chr(65+c)}"
                btn = tk.Button(self.seat_frame, text=seat_num,
                                width=6, height=2,
                                bg="lightgreen",
                                command=lambda s=seat_num: self.cancel_seat(s))
                btn.grid(row=r, column=c, padx=5, pady=5)
                self.seats[seat_num] = btn

    def create_passenger_form(self):
        form_frame = tk.LabelFrame(self.root, text="Passenger Details", padx=10, pady=10)
        form_frame.pack(pady=20)

        tk.Label(form_frame, text="Name:").grid(row=0, column=0, sticky="w")
        tk.Label(form_frame, text="Age:").grid(row=1, column=0, sticky="w")
        tk.Label(form_frame, text="Category:").grid(row=2, column=0, sticky="w")

        self.name_entry = tk.Entry(form_frame)
        self.age_entry = tk.Entry(form_frame)
        self.category_var = tk.StringVar(value="Normal")

        self.name_entry.grid(row=0, column=1, padx=5, pady=5)
        self.age_entry.grid(row=1, column=1, padx=5, pady=5)
        tk.OptionMenu(form_frame, self.category_var, "Normal", "Senior", "Disabled").grid(row=2, column=1, padx=5, pady=5)

        tk.Button(form_frame, text="Book Seat", command=self.add_passenger).grid(row=3, column=0, columnspan=2, pady=10)

    def create_reports(self):
        self.report_label = tk.Label(self.root, text=self.get_report_text(), font=("Arial", 12))
        self.report_label.pack(pady=10)

        tk.Button(self.root, text="Show Report (Sorted by Seat)", command=lambda: self.show_report("seat")).pack(pady=5)
        tk.Button(self.root, text="Show Report (Sorted by Age)", command=lambda: self.show_report("age")).pack(pady=5)
        tk.Button(self.root, text="Show Report (Sorted by Name)", command=lambda: self.show_report("name")).pack(pady=5)

    def create_search_section(self):
        search_frame = tk.LabelFrame(self.root, text="Search", padx=10, pady=10)
        search_frame.pack(pady=20)

        tk.Label(search_frame, text="Seat No:").grid(row=0, column=0)
        self.search_seat_entry = tk.Entry(search_frame)
        self.search_seat_entry.grid(row=0, column=1, padx=5)

        tk.Button(search_frame, text="Search Seat", command=self.search_seat).grid(row=0, column=2, padx=5)

        tk.Label(search_frame, text="Passenger Name:").grid(row=1, column=0)
        self.search_name_entry = tk.Entry(search_frame)
        self.search_name_entry.grid(row=1, column=1, padx=5)

        tk.Button(search_frame, text="Search Name", command=self.search_name).grid(row=1, column=2, padx=5)

    def create_stack_section(self):
        stack_frame = tk.LabelFrame(self.root, text="Cancelled Seat History", padx=10, pady=10)
        stack_frame.pack(pady=20)

        tk.Button(stack_frame, text="Undo Last Cancellation", command=self.undo_cancellation).pack(pady=5)

    def create_export_admin_section(self):
        bottom_frame = tk.LabelFrame(self.root, text="Extra Features", padx=10, pady=10)
        bottom_frame.pack(pady=20)

        tk.Button(bottom_frame, text="Export Report to CSV", command=self.export_report).grid(row=0, column=0, padx=10)
        tk.Button(bottom_frame, text="Admin Panel", command=self.admin_panel).grid(row=0, column=1, padx=10)

    def get_priority(self, category, age):
        if category == "Disabled":
            return 1
        elif category == "Senior" or int(age) >= 60:
            return 2
        else:
            return 3

    def add_passenger(self):
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()
        category = self.category_var.get()

        if not name or not age.isdigit():
            messagebox.showwarning("Input Error", "Please enter valid name and age.")
            return

        age = int(age)
        passenger = {"name": name, "age": age, "category": category}

        if self.available_seats > 0:
            self.allocate_seat(passenger)
        else:
            self.waiting_list.append(passenger)
            messagebox.showinfo("Waiting List", f"No seats available. {name} added to waiting list.")

        self.update_report()
        self.name_entry.delete(0, tk.END)
        self.age_entry.delete(0, tk.END)

    def allocate_seat(self, passenger):
        self.counter += 1
        priority = self.get_priority(passenger["category"], passenger["age"])
        heapq.heappush(self.priority_queue, (priority, self.counter, passenger))

        _, _, best_passenger = heapq.heappop(self.priority_queue)

        for seat_num, btn in self.seats.items():
            if seat_num not in self.allocated:
                self.allocated[seat_num] = best_passenger
                btn.config(bg="red")  # keep clickable
                self.available_seats -= 1
                messagebox.showinfo("Seat Allocated", f"{best_passenger['name']} got seat {seat_num}")
                return

    def cancel_seat(self, seat_num):
        if seat_num in self.allocated:
            passenger = self.allocated.pop(seat_num)
            self.seats[seat_num].config(bg="lightgreen")
            self.available_seats += 1

            # Push cancelled seat into stack
            self.cancel_stack.append((seat_num, passenger))

            messagebox.showinfo("Seat Cancelled", f"Seat {seat_num} cancelled (Passenger: {passenger['name']})")

            if self.waiting_list:
                next_passenger = self.waiting_list.pop(0)
                self.allocate_seat(next_passenger)
        else:
            messagebox.showwarning("Error", f"Seat {seat_num} is not booked.")

        self.update_report()

    def undo_cancellation(self):
        if not self.cancel_stack:
            messagebox.showinfo("Undo", "No cancellation history found.")
            return

        seat_num, passenger = self.cancel_stack.pop()

        if seat_num not in self.allocated:
            self.allocated[seat_num] = passenger
            self.seats[seat_num].config(bg="red")
            self.available_seats -= 1
            messagebox.showinfo("Undo", f"Seat {seat_num} reallocated to {passenger['name']}")
        else:
            messagebox.showwarning("Undo Failed", f"Seat {seat_num} is already occupied.")

        self.update_report()

    def search_seat(self):
        seat_num = self.search_seat_entry.get().strip().upper()
        if not seat_num:
            return

        seat_list = sorted(self.seats.keys())
        low, high = 0, len(seat_list) - 1
        found = None

        while low <= high:
            mid = (low + high) // 2
            if seat_list[mid] == seat_num:
                found = seat_list[mid]
                break
            elif seat_list[mid] < seat_num:
                low = mid + 1
            else:
                high = mid - 1

        if found:
            if found in self.allocated:
                passenger = self.allocated[found]
                messagebox.showinfo("Seat Search", f"Seat {found} booked by {passenger['name']} ({passenger['category']})")
            else:
                messagebox.showinfo("Seat Search", f"Seat {found} is available.")
        else:
            messagebox.showwarning("Not Found", f"Seat {seat_num} does not exist.")

    def search_name(self):
        name = self.search_name_entry.get().strip()
        if not name:
            return

        for seat, passenger in self.allocated.items():
            if passenger["name"].lower() == name.lower():
                messagebox.showinfo("Name Search", f"{name} found at seat {seat}")
                return

        messagebox.showwarning("Not Found", f"Passenger {name} not found.")

    def show_report(self, mode):
        data = [(seat, p) for seat, p in self.allocated.items()]

        if mode == "seat":
            data.sort(key=lambda x: x[0])
        elif mode == "age":
            data.sort(key=lambda x: x[1]["age"])
        elif mode == "name":
            data.sort(key=lambda x: x[1]["name"].lower())

        if not data:
            messagebox.showinfo("Report", "No passengers booked yet.")
            return

        report_text = "\n".join([f"{seat}: {p['name']} ({p['age']}, {p['category']})" for seat, p in data])
        messagebox.showinfo("Passenger Report", report_text)

    def get_report_text(self):
        return f"Available Seats: {self.available_seats} | Booked: {len(self.allocated)} | Waiting List: {len(self.waiting_list)}"

    def update_report(self):
        self.report_label.config(text=self.get_report_text())

    def export_report(self):
        if not self.allocated:
            messagebox.showinfo("Export", "No passengers booked yet.")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                                 filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        with open(file_path, mode="w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Seat No", "Name", "Age", "Category"])
            for seat, passenger in sorted(self.allocated.items()):
                writer.writerow([seat, passenger["name"], passenger["age"], passenger["category"]])

        messagebox.showinfo("Export", f"Report exported successfully to {file_path}")

    def admin_panel(self):
        password = tk.simpledialog.askstring("Admin Login", "Enter admin password:", show="*")
        if password != "admin123":
            messagebox.showerror("Access Denied", "Incorrect password!")
            return

        if not self.allocated:
            messagebox.showinfo("Admin Panel", "No passengers booked yet.")
            return

        report_text = "\n".join([f"{seat}: {p['name']} ({p['age']}, {p['category']})" for seat, p in self.allocated.items()])
        messagebox.showinfo("Admin Panel", report_text)


# Run app
if __name__ == "__main__":
    root = tk.Tk()
    app = BusReservationSystem(root)
    root.mainloop()
