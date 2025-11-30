import customtkinter as ctk
from tkinter import messagebox
from db_connector import get_db_connection
from .theme import NEON_PINK, GREEN_PRICE, BLUE_INSERTED, BG_DARK, TEXT_LIGHT
from datetime import datetime

current_time = datetime.now()

class VendingMachineUI:
    def __init__(self, root, show_admin_login_callback):
        self.root = root
        self.show_admin_login = show_admin_login_callback
        self.total_inserted = 0.0
        self.selected_product_id = None
        self.quantity = 1

        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        self.root.title("Vending Machine - Native App")
        self.root.geometry("1000x700")
        self.root.configure(fg_color=BG_DARK)

        # Top menu
        menu_frame = ctk.CTkFrame(self.root, fg_color=BG_DARK)
        menu_frame.pack(fill="x", padx=10, pady=5)

        vending_btn = ctk.CTkButton(menu_frame, text="Vending Machine", state="disabled", width=150)
        vending_btn.pack(side="left", padx=5)
        admin_btn = ctk.CTkButton(menu_frame, text="Admin", command=self.show_admin_login, width=150)
        admin_btn.pack(side="left", padx=5)

        # Main content
        content_frame = ctk.CTkFrame(self.root, fg_color=BG_DARK)
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Left: Products
        self.products_frame = ctk.CTkScrollableFrame(content_frame, fg_color=BG_DARK)
        self.products_frame.pack(side="left", fill="both", expand=True, padx=(0,10))

        # Right: Controls
        control_frame = ctk.CTkFrame(content_frame, fg_color=BG_DARK, border_color=NEON_PINK, border_width=2)
        control_frame.pack(side="right", fill="y", padx=(10,0))

        # Product ID entry
        ctk.CTkLabel(control_frame, text="Product ID:", text_color=TEXT_LIGHT).pack(pady=(10,0))
        self.product_id_entry = ctk.CTkEntry(control_frame, width=120)
        self.product_id_entry.pack(pady=5)

        # Quantity
        ctk.CTkLabel(control_frame, text="Quantity:", text_color=TEXT_LIGHT).pack()
        self.quantity_spinbox = ctk.CTkEntry(control_frame, width=80)
        self.quantity_spinbox.insert(0, "1")
        self.quantity_spinbox.pack(pady=5)

        # Insert Money
        ctk.CTkLabel(control_frame, text="Insert Money:", text_color=TEXT_LIGHT).pack(pady=(10,5))
        money_frame = ctk.CTkFrame(control_frame, fg_color=BG_DARK)
        money_frame.pack()
        for val in [1, 5, 10, 20, 25, 50, 100]:
            btn = ctk.CTkButton(money_frame, text=f"Rs {val}", width=60,
                                command=lambda v=val: self.insert_money(v))
            btn.pack(side="left", padx=2, pady=2)

        # Total Inserted
        self.total_label = ctk.CTkLabel(control_frame, text="Total Inserted: Rs 0.00",
                                        text_color=BLUE_INSERTED, font=("Inter", 14, "bold"))
        self.total_label.pack(pady=10)

        # Purchase & Cancel
        ctk.CTkButton(control_frame, text="Purchase", command=self.purchase).pack(pady=5)
        ctk.CTkButton(control_frame, text="Cancel", command=self.cancel_transaction).pack(pady=5)

        # Terminal log
        self.terminal = ctk.CTkTextbox(control_frame, width=200, height=150, font=("Courier", 10))
        self.terminal.pack(pady=10)
        self.log("System ready. Select a product or enter ID.")

    def log(self, msg):
        self.terminal.insert("end", msg + "\n")
        self.terminal.see("end")

    def insert_money(self, amount):
        self.total_inserted += amount
        self.total_label.configure(text=f"Total Inserted: Rs {self.total_inserted:.2f}")
        self.log(f"Inserted Rs {amount}. Total: Rs {self.total_inserted:.2f}")

    def load_products(self):
        conn = get_db_connection()
        if not conn:
            self.log("❌ DB connection failed!")
            return

        try:
            cur = conn.cursor()
            cur.execute("SELECT item_id, name, price, quantity, product_type FROM products ORDER BY product_type, item_id")
            products = cur.fetchall()
            cur.close()
            conn.close()

            # Clear frame
            for widget in self.products_frame.winfo_children():
                widget.destroy()

            current_type = None
            for p in products:
                if p['product_type'] != current_type:
                    current_type = p['product_type']
                    title = "Snacks" if current_type == "snack" else "Drinks"
                    ctk.CTkLabel(self.products_frame, text=title, text_color=NEON_PINK,
                                 font=("Inter", 16, "bold")).pack(anchor="w", pady=(10,5))

                frame = ctk.CTkFrame(self.products_frame, fg_color="#111111", border_width=1, border_color="#444444")
                frame.pack(fill="x", pady=2)
                text = f"ID: {p['item_id']} | {p['name']} | Stock: {p['quantity']}"
                label = ctk.CTkLabel(frame, text=text, text_color=TEXT_LIGHT, anchor="w")
                label.pack(side="left", padx=10, fill="x", expand=True)
                price_label = ctk.CTkLabel(frame, text=f"Rs {p['price']:.2f}", text_color=GREEN_PRICE, width=80)
                price_label.pack(side="right", padx=10)

                # Click to select
                def on_click(pid=p['item_id']):
                    self.select_product(pid)
                frame.bind("<Button-1>", lambda e, pid=p['item_id']: self.select_product(pid))
                label.bind("<Button-1>", lambda e, pid=p['item_id']: self.select_product(pid))
                price_label.bind("<Button-1>", lambda e, pid=p['item_id']: self.select_product(pid))

        except Exception as e:
            self.log(f"❌ Load error: {e}")

    def select_product(self, item_id):
        self.selected_product_id = item_id
        self.product_id_entry.delete(0, "end")
        self.product_id_entry.insert(0, str(item_id))
        self.log(f"Selected product ID: {item_id}")

    def purchase(self):
        try:
            item_id = int(self.product_id_entry.get())
            quantity = int(self.quantity_spinbox.get())
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid Product ID and Quantity.")
            return

        if self.total_inserted <= 0:
            messagebox.showwarning("No Money", "Please insert money first.")
            return

        # Fetch product price
        conn = get_db_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.")
            return

        try:
            cur = conn.cursor()
            cur.execute("SELECT price, quantity, name FROM products WHERE item_id = %s", (item_id,))
            product = cur.fetchone()
            if not product:
                messagebox.showerror("Not Found", "Product ID not found.")
                return

            price = float(product['price'])
            stock = product['quantity']
            name = product['name']

            if quantity > stock:
                messagebox.showerror("Out of Stock", f"Only {stock} left in stock.")
                return

            total_cost = price * quantity
            if self.total_inserted < total_cost:
                messagebox.showerror("Insufficient Funds", f"Need Rs {total_cost:.2f}, you inserted Rs {self.total_inserted:.2f}")
                return

            # Calculate change
            change = self.total_inserted - total_cost

            # --- Record Transaction ---
            inserted_denom = self.calculate_denominations(self.total_inserted)
            change_denom = self.calculate_denominations(change)

            # Insert into transactions_inserted
            cur.execute("""
                INSERT INTO transactions_inserted 
                (item_id, quantity, amount_inserted, coin_rs1, coin_rs5, coin_rs10, coin_rs20, note_rs25, note_rs50, note_rs100, date_time)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                item_id, quantity, self.total_inserted,
                inserted_denom['rs1'], inserted_denom['rs5'], inserted_denom['rs10'], inserted_denom['rs20'],
                inserted_denom['rs25'], inserted_denom['rs50'], inserted_denom['rs100'],
                current_time
            ))

            # Insert into transactions_change (if change > 0)
            if change > 0:
                cur.execute("""
                    INSERT INTO transactions_change (change_returned, coin_rs1, coin_rs5, coin_rs10, coin_rs20, date_time)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (change, change_denom['rs1'], change_denom['rs5'], change_denom['rs10'], change_denom['rs20'], current_time))

            # Update product stock
            cur.execute("UPDATE products SET quantity = quantity - %s WHERE item_id = %s", (quantity, item_id))

            conn.commit()
            cur.close()
            conn.close()

            self.log(f"✅ Purchased {quantity}x {name} for Rs {total_cost:.2f}")
            if change > 0:
                self.log(f"💵 Change returned: Rs {change:.2f}")
            messagebox.showinfo("Success", f"Purchase complete!\nChange: Rs {change:.2f}")

            self.reset_transaction()

        except Exception as e:
            messagebox.showerror("Transaction Failed", str(e))
            self.log(f"❌ Purchase error: {e}")

    def calculate_denominations(self, amount):
        amt = int(round(amount))
        denom = {'rs1':0, 'rs5':0, 'rs10':0, 'rs20':0, 'rs25':0, 'rs50':0, 'rs100':0}
        notes = [100, 50, 25, 20, 10, 5, 1]
        for note in notes:
            if amt >= note:
                count = amt // note
                if note == 100: denom['rs100'] = count
                elif note == 50: denom['rs50'] = count
                elif note == 25: denom['rs25'] = count
                elif note == 20: denom['rs20'] = count
                elif note == 10: denom['rs10'] = count
                elif note == 5: denom['rs5'] = count
                elif note == 1: denom['rs1'] = count
                amt -= note * count
        return denom

    def cancel_transaction(self):
        self.reset_transaction()
        self.log("🔄 Transaction cancelled. Money refunded.")

    def reset_transaction(self):
        self.total_inserted = 0.0
        self.selected_product_id = None
        self.quantity_spinbox.delete(0, "end")
        self.quantity_spinbox.insert(0, "1")
        self.product_id_entry.delete(0, "end")
        self.total_label.configure(text="Total Inserted: Rs 0.00")