import customtkinter as ctk

# Set appearance and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

NEON_PINK = "#ff00ff"
NEON_PURPLE = "#bf00ff"
GREEN_PRICE = "#00ff80"
BLUE_INSERTED = "#00bfff"
BG_DARK = "#000000"
TEXT_LIGHT = "#ffffff"

def apply_custom_theme(widget):
    if isinstance(widget, ctk.CTkFrame):
        widget.configure(fg_color=BG_DARK, border_color=NEON_PINK, border_width=2)
    elif isinstance(widget, ctk.CTkButton):
        widget.configure(
            fg_color=BG_DARK,
            hover_color="#111111",
            border_color=NEON_PURPLE,
            border_width=2,
            text_color=TEXT_LIGHT
        )
    # Add more as needed