import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

from encryption_engine import encrypt_file, decrypt_file
from auth import login, register
from database import get_all_users, init_db

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Current logged-in user (dict or None)
current_user = None


class LoginFrame(ctk.CTkFrame):
    """Login and Register screen."""

    def __init__(self, parent, on_login_success, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_login_success = on_login_success

        # Title
        ctk.CTkLabel(self, text="🔐 File Encryption Tool", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(20, 30))

        # Username
        ctk.CTkLabel(self, text="Username:").pack(anchor="w", padx=20)
        self.username_entry = ctk.CTkEntry(self, placeholder_text="Enter username", width=280)
        self.username_entry.pack(padx=20, pady=(0, 15))

        # Password
        ctk.CTkLabel(self, text="Password:").pack(anchor="w", padx=20)
        self.password_entry = ctk.CTkEntry(self, placeholder_text="Enter password", show="*", width=280)
        self.password_entry.pack(padx=20, pady=(0, 20))

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=10)
        ctk.CTkButton(btn_frame, text="Login", command=self.do_login, width=120).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Register", command=self.do_register, width=120, fg_color="gray").pack(side="left", padx=5)

        self.status_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.status_label.pack(pady=15)

    def do_login(self):
        global current_user
        u = self.username_entry.get().strip()
        p = self.password_entry.get()
        if not u or not p:
            self.status_label.configure(text="Enter username and password.", text_color="red")
            return
        success, msg, user = login(u, p)
        if success:
            current_user = user
            self.on_login_success()
        else:
            self.status_label.configure(text=msg, text_color="red")

    def do_register(self):
        u = self.username_entry.get().strip()
        p = self.password_entry.get()
        if not u or not p:
            self.status_label.configure(text="Enter username and password.", text_color="red")
            return
        success, msg = register(u, p)
        if success:
            self.status_label.configure(text="Registered! You can login now.", text_color="green")
        else:
            self.status_label.configure(text=msg, text_color="red")


class EncryptionApp(ctk.CTkFrame):
    """Main encryption screen."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)

        # Header with user info and logout
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 0))
        ctk.CTkLabel(header, text=f"Logged in as {current_user['username']}", text_color="gray").pack(side="left")
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")
        if current_user.get("role") == "admin":
            ctk.CTkButton(btn_frame, text="Admin", command=self.open_admin, width=80).pack(side="left", padx=3)
        ctk.CTkButton(btn_frame, text="Logout", command=self.logout, width=80, fg_color="gray").pack(side="left", padx=3)

        # Title
        ctk.CTkLabel(self, text="🔐 File Encryption Tool", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(10, 25))

        # File selection
        file_frame = ctk.CTkFrame(self, fg_color="transparent")
        file_frame.pack(fill="x", padx=20, pady=8)
        ctk.CTkLabel(file_frame, text="Select File:", width=100).pack(side="left", padx=(0, 10))
        self.file_entry = ctk.CTkEntry(file_frame, placeholder_text="No file selected", width=280)
        self.file_entry.pack(side="left", padx=5, fill="x", expand=True)
        ctk.CTkButton(file_frame, text="Browse", command=self.browse_file, width=90).pack(side="left", padx=5)

        # Key input
        key_frame = ctk.CTkFrame(self, fg_color="transparent")
        key_frame.pack(fill="x", padx=20, pady=8)
        ctk.CTkLabel(key_frame, text="Enter Key:", width=100).pack(side="left", padx=(0, 10))
        self.key_entry = ctk.CTkEntry(key_frame, placeholder_text="Numeric key", show="*", width=280)
        self.key_entry.pack(side="left", padx=5, fill="x", expand=True)

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=25)
        ctk.CTkButton(btn_frame, text="🔒 Encrypt", command=self.encrypt, width=140, height=38, fg_color="green", hover_color="darkgreen",
                      font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="🔓 Decrypt", command=self.decrypt, width=140, height=38, fg_color="red", hover_color="darkred",
                      font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=8)

        self.status_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.status_label.pack(pady=12)

    def browse_file(self):
        f = filedialog.askopenfilename()
        if f:
            self.file_entry.delete(0, "end")
            self.file_entry.insert(0, f)

    def encrypt(self):
        self.run_op(encrypt_file, "Encrypting...")

    def decrypt(self):
        self.run_op(decrypt_file, "Decrypting...")

    def run_op(self, operation, status_text):
        f = self.file_entry.get()
        k = self.key_entry.get()
        self.status_label.configure(text=status_text)
        if not f or not os.path.isfile(f):
            messagebox.showerror("Error", "Please select a valid file.")
            self.status_label.configure(text="")
            return
        if not k or not k.isdigit():
            messagebox.showerror("Error", "Key must be a number.")
            self.status_label.configure(text="")
            return
        ok, msg = operation(f, int(k))
        if ok:
            messagebox.showinfo("Success", msg)
            self.status_label.configure(text="✓ " + msg, text_color="green")
        else:
            messagebox.showerror("Error", msg)
            self.status_label.configure(text="✗ " + msg, text_color="red")

    def open_admin(self):
        AdminWindow(self.winfo_toplevel())

    def logout(self):
        global current_user
        current_user = None
        self.master.switch_to_login()


class AdminWindow(ctk.CTkToplevel):
    """Admin panel: grant/revoke user access."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.title("Admin - User Access")
        self.geometry("480x360")
        self.resizable(True, True)

        ctk.CTkLabel(self, text="User Access Management", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=15)
        ctk.CTkLabel(self, text="Grant or revoke access for users.", text_color="gray").pack(pady=(0, 15))

        # Listbox for users
        self.list_frame = ctk.CTkScrollableFrame(self, width=420, height=180)
        self.list_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.refresh_list()

    def refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        init_db()
        users = get_all_users()
        for u in users:
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.pack(fill="x", pady=4)
            role_badge = " (admin)" if u["role"] == "admin" else ""
            status = "✓ Active" if u["is_active"] else "✗ Revoked"
            ctk.CTkLabel(row, text=f"{u['username']}{role_badge} — {status}", width=240).pack(side="left")
            if u["role"] != "admin":
                if u["is_active"]:
                    ctk.CTkButton(row, text="Revoke", command=lambda uid=u["id"]: self.toggle(uid, False), width=70, height=28, fg_color="red").pack(side="right", padx=4)
                else:
                    ctk.CTkButton(row, text="Grant", command=lambda uid=u["id"]: self.toggle(uid, True), width=70, height=28, fg_color="green").pack(side="right", padx=4)

    def toggle(self, user_id: int, grant: bool):
        from auth import admin_set_access
        ok, msg = admin_set_access(user_id, grant)
        if ok:
            messagebox.showinfo("Success", msg)
            self.refresh_list()
        else:
            messagebox.showerror("Error", msg)


class AppContainer(ctk.CTkFrame):
    """Holds login or main app; switches between them."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.login_frame = None
        self.app_frame = None
        self.show_login()

    def show_login(self):
        if self.app_frame:
            self.app_frame.destroy()
            self.app_frame = None
        self.login_frame = LoginFrame(self, on_login_success=self.show_app)
        self.login_frame.pack(fill="both", expand=True)

    def show_app(self):
        if self.login_frame:
            self.login_frame.destroy()
            self.login_frame = None
        self.app_frame = EncryptionApp(self)
        self.app_frame.pack(fill="both", expand=True)

    def switch_to_login(self):
        self.show_login()


if __name__ == "__main__":
    init_db()
    root = ctk.CTk()
    root.title("File Encryption Tool")
    root.geometry("520x420")
    root.resizable(True, True)
    container = AppContainer(root)
    container.pack(fill="both", expand=True, padx=20, pady=20)
    root.mainloop()
