import tkinter as tk
from tkinter import messagebox, scrolledtext
import random


class SeatingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Classroom Seating Arrangement")
        self.geometry("700x600")

        # Input fields
        self.create_widgets()

    def create_widgets(self):
        row = 0
        tk.Label(self, text="Number of Rows:").grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.rows_entry = tk.Entry(self)
        self.rows_entry.grid(row=row, column=1, pady=5)

        row += 1
        tk.Label(self, text="Number of Columns:").grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.cols_entry = tk.Entry(self)
        self.cols_entry.grid(row=row, column=1, pady=5)

        row += 1
        tk.Label(self, text="Bench Capacity (students per bench):").grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.bench_capacity_entry = tk.Entry(self)
        self.bench_capacity_entry.grid(row=row, column=1, pady=5)

        row += 1
        tk.Label(self, text="Total Students:").grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.total_students_entry = tk.Entry(self)
        self.total_students_entry.grid(row=row, column=1, pady=5)

        row += 1
        tk.Label(self, text="Number of Boys:").grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.boys_entry = tk.Entry(self)
        self.boys_entry.grid(row=row, column=1, pady=5)

        row += 1
        tk.Label(self, text="Number of Girls:").grid(row=row, column=0, sticky='w', padx=10, pady=5)
        self.girls_entry = tk.Entry(self)
        self.girls_entry.grid(row=row, column=1, pady=5)

        row += 1
        self.generate_btn = tk.Button(self, text="Generate Seating", command=self.generate_seating)
        self.generate_btn.grid(row=row, column=0, columnspan=2, pady=15)

        row += 1
        # Scrollable text area for output
        self.output_area = scrolledtext.ScrolledText(self, width=80, height=25)
        self.output_area.grid(row=row, column=0, columnspan=3, padx=10, pady=10)

    def validate_inputs(self):
        try:
            rows = int(self.rows_entry.get())
            cols = int(self.cols_entry.get())
            bench_capacity = int(self.bench_capacity_entry.get())
            total_students = int(self.total_students_entry.get())
            boys = int(self.boys_entry.get())
            girls = int(self.girls_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "All inputs must be integers.")
            return None

        if rows <= 0 or cols <= 0 or bench_capacity <= 0:
            messagebox.showerror("Invalid Input", "Rows, columns, and bench capacity must be positive integers.")
            return None

        if boys + girls != total_students:
            messagebox.showerror("Mismatch", "Sum of boys and girls must equal total students.")
            return None

        if total_students > rows * cols * bench_capacity:
            messagebox.showerror("Capacity Error", "Not enough benches for all students with given bench capacity.")
            return None

        return rows, cols, bench_capacity, total_students, boys, girls

    def generate_seating(self):
        inputs = self.validate_inputs()
        if not inputs:
            return
        rows, cols, bench_capacity, total_students, boys, girls = inputs

        # Create shuffled lists of students
        boys_list = [f"Boy{i + 1}" for i in range(boys)]
        girls_list = [f"Girl{i + 1}" for i in range(girls)]
        random.shuffle(boys_list)
        random.shuffle(girls_list)

        total_benches = rows * cols

        # Calculate bench requirements for boys and girls
        boys_benches = (boys + bench_capacity - 1) // bench_capacity
        girls_benches = (girls + bench_capacity - 1) // bench_capacity

        if boys_benches + girls_benches > total_benches:
            messagebox.showerror("Capacity Error", "Not enough benches to seat boys and girls separately.")
            return

        # Fill benches with boys first, then girls
        benches = []
        # Fill boys benches
        for _ in range(boys_benches):
            bench = []
            for _ in range(min(bench_capacity, len(boys_list))):
                bench.append(boys_list.pop())
            benches.append(bench)
        # Fill girls benches
        for _ in range(girls_benches):
            bench = []
            for _ in range(min(bench_capacity, len(girls_list))):
                bench.append(girls_list.pop())
            benches.append(bench)
        # Fill remaining benches with empty list if any
        while len(benches) < total_benches:
            benches.append([])

        # Map benches to classroom layout in a way boys benches first then girls
        arrangement = []
        bench_idx = 0
        for r in range(rows):
            row_arr = []
            for c in range(cols):
                row_arr.append(benches[bench_idx])
                bench_idx += 1
            arrangement.append(row_arr)

        # Display arrangement in output_area
        self.output_area.delete('1.0', tk.END)
        for r_idx, row in enumerate(arrangement):
            self.output_area.insert(tk.END, f"Row {r_idx + 1}:\n")
            for c_idx, bench in enumerate(row):
                if bench:
                    names = ', '.join(bench)
                    self.output_area.insert(tk.END, f"  Bench {c_idx + 1}: {names}\n")
                else:
                    self.output_area.insert(tk.END, f"  Bench {c_idx + 1}: Empty\n")
            self.output_area.insert(tk.END, "\n")


if __name__ == "__main__":
    app = SeatingApp()
    app.mainloop()
