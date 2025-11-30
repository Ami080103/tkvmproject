import customtkinter as ctk
from tkinter import ttk, messagebox
from db_connector import get_db_connection
from .theme import BG_DARK, TEXT_LIGHT, NEON_PINK

class AdminPanel:
    def __init__(self, root, back_to_vending_callback, logout_callback):
        self.root = root
        self.back_to_vending = back_to_vending_callback
        self.logout = logout_callback
        self.setup_ui()
        self.load_transaction_history()
        self.load_products()

    def setup_ui(self):
        self.root.title("Admin Panel")
        self.root.geometry("1000x700")
        self.root.configure(fg_color=BG_DARK)

        # Menu
        menu_frame = ctk.CTkFrame(self.root, fg_color=BG_DARK)
        menu_frame.pack(fill="x", padx=10, pady=5)

        vending_btn = ctk.CTkButton(menu_frame, text="Vending Machine", command=self.back_to_vending, width=150)
        vending_btn.pack(side="left", padx=5)
        logout_btn = ctk.CTkButton(menu_frame, text="Logout", command=self.logout, width=100)
        logout_btn.pack(side="right", padx=5)

        # Create tab view for Transactions and Products
        self.tabview = ctk.CTkTabview(self.root, width=900, height=500)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=10)

        # Add tabs
        self.tabview.add("Transaction History")
        self.tabview.add("Product Management")

        # --- Transaction History Tab ---
        self.setup_transaction_tab()

        # --- Product Management Tab ---
        self.setup_product_tab()

    def setup_transaction_tab(self):
        # Treeview for history
        tree_frame = ctk.CTkFrame(self.tabview.tab("Transaction History"), fg_color=BG_DARK)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#222222", foreground=TEXT_LIGHT, fieldbackground="#222222", font=("Inter", 10))
        style.configure("Treeview.Heading", background="#333333", foreground=NEON_PINK, font=("Inter", 10, "bold"))

        self.transaction_tree = ttk.Treeview(tree_frame, columns=("ID", "Item", "Qty", "Inserted", "Change", "Time"), show="headings")
        self.transaction_tree.heading("ID", text="Trans ID")
        self.transaction_tree.heading("Item", text="Item ID")
        self.transaction_tree.heading("Qty", text="Qty")
        self.transaction_tree.heading("Inserted", text="Amount Inserted")
        self.transaction_tree.heading("Change", text="Change Returned")
        self.transaction_tree.heading("Time", text="Date & Time")
        self.transaction_tree.column("ID", width=80)
        self.transaction_tree.column("Item", width=80)
        self.transaction_tree.column("Qty", width=60)
        self.transaction_tree.column("Inserted", width=120)
        self.transaction_tree.column("Change", width=120)
        self.transaction_tree.column("Time", width=180)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.transaction_tree.yview)
        self.transaction_tree.configure(yscroll=scrollbar.set)

        self.transaction_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_product_tab(self):
        list_frame = ctk.CTkFrame(self.tabview.tab("Product Management"), fg_color=BG_DARK)
        list_frame.pack(side="left", fill="both", expand=True, padx=(10,5), pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#222222", foreground=TEXT_LIGHT, fieldbackground="#222222", font=("Inter", 10))
        style.configure("Treeview.Heading", background="#333333", foreground=NEON_PINK, font=("Inter", 10, "bold"))

        self.product_tree = ttk.Treeview(list_frame, columns=("ID", "Name", "Price", "Qty", "Type"), show="headings")
        self.product_tree.heading("ID", text="Item ID")
        self.product_tree.heading("Name", text="Name")
        self.product_tree.heading("Price", text="Price")
        self.product_tree.heading("Qty", text="Quantity")
        self.product_tree.heading("Type", text="Type")
        self.product_tree.column("ID", width=80)
        self.product_tree.column("Name", width=150)
        self.product_tree.column("Price", width=80)
        self.product_tree.column("Qty", width=80)
        self.product_tree.column("Type", width=100)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.product_tree.yview)
        self.product_tree.configure(yscroll=scrollbar.set)

        self.product_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.product_tree.bind("<<TreeviewSelect>>", self.on_product_select)

        control_frame = ctk.CTkFrame(self.tabview.tab("Product Management"), fg_color=BG_DARK)
        control_frame.pack(side="right", fill="y", padx=(5,10), pady=10)

        ctk.CTkLabel(control_frame, text="Item ID:", text_color=TEXT_LIGHT).pack(anchor="w", padx=10, pady=(10,0))
        self.item_id_entry = ctk.CTkEntry(control_frame, width=150)
        self.item_id_entry.pack(padx=10, pady=5)

        ctk.CTkLabel(control_frame, text="Name:", text_color=TEXT_LIGHT).pack(anchor="w", padx=10, pady=(5,0))
        self.name_entry = ctk.CTkEntry(control_frame, width=150)
        self.name_entry.pack(padx=10, pady=5)

        ctk.CTkLabel(control_frame, text="Price:", text_color=TEXT_LIGHT).pack(anchor="w", padx=10, pady=(5,0))
        self.price_entry = ctk.CTkEntry(control_frame, width=150)
        self.price_entry.pack(padx=10, pady=5)

        ctk.CTkLabel(control_frame, text="Quantity:", text_color=TEXT_LIGHT).pack(anchor="w", padx=10, pady=(5,0))
        self.qty_entry = ctk.CTkEntry(control_frame, width=150)
        self.qty_entry.pack(padx=10, pady=5)

        ctk.CTkLabel(control_frame, text="Type:", text_color=TEXT_LIGHT).pack(anchor="w", padx=10, pady=(5,0))
        self.type_option = ctk.CTkOptionMenu(control_frame, values=["snack", "drink"], width=150)
        self.type_option.pack(padx=10, pady=5)

        # Buttons
        ctk.CTkButton(control_frame, text="Add Product", command=self.add_product, width=150).pack(pady=5)
        ctk.CTkButton(control_frame, text="Update Product", command=self.update_product, width=150).pack(pady=5)
        ctk.CTkButton(control_frame, text="Delete Product", command=self.delete_product, width=150, fg_color="red").pack(pady=5)

        # Clear button
        ctk.CTkButton(control_frame, text="Clear Fields", command=self.clear_product_fields, width=150).pack(pady=10)

    def on_product_select(self, event):
        selection = self.product_tree.selection()
        if selection:
            item = self.product_tree.item(selection[0])
            values = item["values"]
            self.item_id_entry.delete(0, "end")
            self.item_id_entry.insert(0, values[0])
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, values[1])
            self.price_entry.delete(0, "end")
            self.price_entry.insert(0, values[2])
            self.qty_entry.delete(0, "end")
            self.qty_entry.insert(0, values[3])
            self.type_option.set(values[4])

    def clear_product_fields(self):
        self.item_id_entry.delete(0, "end")
        self.name_entry.delete(0, "end")
        self.price_entry.delete(0, "end")
        self.qty_entry.delete(0, "end")
        self.type_option.set("snack")

    def load_transaction_history(self):
        conn = get_db_connection()
        if not conn:
            return

        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT i.transaction_id, i.item_id, i.quantity, i.amount_inserted,
                       COALESCE(c.change_returned, 0) as change_returned,
                       i.date_time
                FROM transactions_inserted i
                LEFT JOIN transactions_change c ON c.date_time = i.date_time
                ORDER BY i.date_time DESC
                LIMIT 100
            """)
            rows = cur.fetchall()
            cur.close()
            conn.close()

            for row in self.transaction_tree.get_children():
                self.transaction_tree.delete(row)

            for row in rows:
                self.transaction_tree.insert("", "end", values=(
                    row['transaction_id'],
                    row['item_id'],
                    row['quantity'],
                    f"Rs {row['amount_inserted']:.2f}",
                    f"Rs {row['change_returned']:.2f}",
                    row['date_time'].strftime("%Y-%m-%d %H:%M:%S")
                ))

        except Exception as e:
            print(f"Admin load error: {e}")

    def load_products(self):
        conn = get_db_connection()
        if not conn:
            return

        try:
            cur = conn.cursor()
            cur.execute("SELECT item_id, name, price, quantity, product_type FROM products ORDER BY product_type, item_id")
            products = cur.fetchall()
            cur.close()
            conn.close()

            for row in self.product_tree.get_children():
                self.product_tree.delete(row)

            for p in products:
                self.product_tree.insert("", "end", values=(
                    p['item_id'],
                    p['name'],
                    f"Rs {p['price']:.2f}",
                    p['quantity'],
                    p['product_type']
                ))

        except Exception as e:
            print(f"Load products error: {e}")

    def add_product(self):
        try:
            item_id = int(self.item_id_entry.get())
            name = self.name_entry.get()
            price = float(self.price_entry.get())
            quantity = int(self.qty_entry.get())
            product_type = self.type_option.get()
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid values for ID, Price, and Quantity.")
            return

        conn = get_db_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.")
            return

        try:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO products (item_id, name, price, quantity, product_type)
                VALUES (%s, %s, %s, %s, %s)
            """, (item_id, name, price, quantity, product_type))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo("Success", "Product added successfully!")
            self.load_products()
            self.clear_product_fields()
        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to add product: {e}")

    def update_product(self):
        try:
            item_id = int(self.item_id_entry.get())
            name = self.name_entry.get()
            price = float(self.price_entry.get())
            quantity = int(self.qty_entry.get())
            product_type = self.type_option.get()
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid values for ID, Price, and Quantity.")
            return

        conn = get_db_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.")
            return

        try:
            cur = conn.cursor()
            cur.execute("""
                UPDATE products
                SET name = %s, price = %s, quantity = %s, product_type = %s
                WHERE item_id = %s
            """, (name, price, quantity, product_type, item_id))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo("Success", "Product updated successfully!")
            self.load_products()
            self.clear_product_fields()
        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to update product: {e}")

    def delete_product(self):
        try:
            item_id = int(self.item_id_entry.get())
        except ValueError:
            messagebox.showerror("Input Error", "Please enter a valid Item ID.")
            return

        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete product ID {item_id}?"):
            return

        conn = get_db_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.")
            return

        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM products WHERE item_id = %s", (item_id,))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo("Success", "Product deleted successfully!")
            self.load_products()
            self.clear_product_fields()
        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to delete product: {e}")
