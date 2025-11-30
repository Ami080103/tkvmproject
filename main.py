import customtkinter as ctk
from ui.main_window import VendingMachineUI
from ui.admin_window import AdminPanel

#admin hardcoded
ADMIN_USERNAME = "yanish"
ADMIN_PASSWORD = "zaqwsxcde"

class App:
    def __init__(self):
        self.root = ctk.CTk()
        self.current_window = None
        self.show_vending_machine()

    def show_vending_machine(self):
        self.clear_window()
        self.current_window = VendingMachineUI(self.root, self.show_admin_login)

    def show_admin_login(self):
        self.clear_window()
        self.login_window()

    def login_window(self):
        login_frame = ctk.CTkFrame(self.root, fg_color="#000000")
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(login_frame, text="Admin Login", font=("Inter", 18, "bold"), text_color="#ff00ff").pack(pady=10)
        user_entry = ctk.CTkEntry(login_frame, placeholder_text="Username", width=200)
        user_entry.pack(pady=5)
        pass_entry = ctk.CTkEntry(login_frame, placeholder_text="Password", show="*", width=200)
        pass_entry.pack(pady=5)

        def attempt_login():
            if user_entry.get() == ADMIN_USERNAME and pass_entry.get() == ADMIN_PASSWORD:
                login_frame.destroy()
                self.show_admin_panel()
            else:
                ctk.CTkLabel(login_frame, text="Invalid credentials", text_color="red").pack(pady=5)

        ctk.CTkButton(login_frame, text="Login", command=attempt_login).pack(pady=10)

    def show_admin_panel(self):
        self.clear_window()
        self.current_window = AdminPanel(self.root, self.show_vending_machine, self.show_vending_machine)

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = App()
    app.run()