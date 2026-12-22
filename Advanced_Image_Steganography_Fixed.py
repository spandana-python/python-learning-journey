import os
import sqlite3
import tempfile
import webbrowser
from datetime import datetime
from email.message import EmailMessage
import smtplib
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk
from stegano import lsb
from cryptography.fernet import Fernet, InvalidToken


# -------------------- APP CONFIGURATION --------------------

APP_TITLE = "Advanced Image Steganography"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")
LOGO_PATH = r"D:\Python\logo.png"

BG = "#071B34"
PANEL = "#102A43"
ACCENT = "#00E5FF"
GREEN = "#00C853"
WHITE = "#FFFFFF"

root = tk.Tk()
root.title("Advanced Image Steganography - Login")
root.geometry("450x390")
root.configure(bg=BG)
root.resizable(False, False)

progress = None
status_label = None
clock_label = None
logo_photo = None


# -------------------- DATABASE --------------------

def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                email TEXT PRIMARY KEY,
                password TEXT NOT NULL
            )
        """)
        conn.commit()


# -------------------- LOGIN / REGISTRATION --------------------

def register_user():
    email = email_entry.get().strip().lower()
    password = password_entry.get().strip()

    if not email or not password:
        messagebox.showerror("Error", "Please fill in email and password.")
        return

    if "@" not in email or "." not in email:
        messagebox.showerror("Invalid Email", "Please enter a valid email address.")
        return

    if len(password) < 6:
        messagebox.showerror("Weak Password", "Password must contain at least 6 characters.")
        return

    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (email, password) VALUES (?, ?)",
                (email, password)
            )
            conn.commit()

        messagebox.showinfo("Success", "Registration successful. You can now log in.")
        

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "This user already exists.")


def check_login():
    email = email_entry.get().strip().lower()
    password = password_entry.get().strip()

    if not email or not password:
        messagebox.showerror("Error", "Please enter email and password.")
        return

    with get_connection() as conn:
        user = conn.execute(
            "SELECT email FROM users WHERE email = ? AND password = ?",
            (email, password)
        ).fetchone()

    if user:
        open_main_project()
    else:
        messagebox.showerror("Login Failed", "Invalid email or password.")


# -------------------- COMMON UI HELPERS --------------------

def modern_button(parent, text, color, command):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        font=("Segoe UI", 11, "bold"),
        width=25,
        height=2
    )


def set_status(message, value=None):
    if status_label and status_label.winfo_exists():
        status_label.config(text=message)
    if progress and progress.winfo_exists() and value is not None:
        progress["value"] = value
    root.update_idletasks()


def update_clock():
    if clock_label and clock_label.winfo_exists():
        clock_label.config(text=datetime.now().strftime("%d-%m-%Y  |  %H:%M:%S"))
        root.after(1000, update_clock)


# -------------------- PROJECT INFORMATION --------------------

def project_info():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Project Information</title>
        <style>
            body { font-family: Arial; margin: 30px; color: #222; }
            h1, h2 { color: #123456; }
            table { border-collapse: collapse; width: 100%; margin-bottom: 20px; }
            th, td { border: 1px solid #ccc; padding: 9px; text-align: left; }
            th { background-color: #eaf2f8; }
        </style>
    </head>
    <body>
        <h1>Advanced Image Steganography</h1>
        <p>
            This project demonstrates secure communication by encrypting a message
            and hiding the encrypted data inside an image using Least Significant
            Bit (LSB) steganography. The application uses Fernet authenticated
            encryption and can email the encoded image and its secret key.
        </p>

        <h2>Project Details</h2>
        <table>
            <tr><th>Project Name</th><td>Advanced Image Steganography</td></tr>
            <tr><th>Description</th><td>Hide and extract encrypted messages inside images</td></tr>
            <tr><th>Project Status</th><td>Completed</td></tr>
        </table>

        <h2>Key Features</h2>
        <table>
            <tr><th>S.No</th><th>Feature</th></tr>
            <tr><td>1</td><td>Fernet authenticated message encryption</td></tr>
            <tr><td>2</td><td>LSB image steganography</td></tr>
            <tr><td>3</td><td>Email distribution of encoded image and key</td></tr>
            <tr><td>4</td><td>PNG image support for encoded output</td></tr>
            <tr><td>5</td><td>Secure message recovery using the secret key</td></tr>
            <tr><td>6</td><td>User login and registration</td></tr>
        </table>

        <h2>Technology Used</h2>
        <table>
            <tr><th>Component</th><th>Technology</th></tr>
            <tr><td>GUI</td><td>Python Tkinter</td></tr>
            <tr><td>Database</td><td>SQLite</td></tr>
            <tr><td>Encryption</td><td>Python Cryptography - Fernet</td></tr>
            <tr><td>Steganography</td><td>Stegano LSB</td></tr>
        </table>
    </body>
    </html>
    """

    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", delete=False, suffix=".html"
        ) as temp_file:
            temp_file.write(html_content)
            file_path = temp_file.name

        webbrowser.open_new_tab(file_path)

    except OSError as error:
        messagebox.showerror("Error", f"Could not open project information:\n{error}")


# -------------------- HIDE SECRET MESSAGE --------------------

def open_hide_window():
    win = tk.Toplevel(root)
    win.title("Secure Message Embedding")
    win.geometry("760x490")
    win.configure(bg=BG)
    win.resizable(False, False)

    tk.Label(
        win, text="🔒 Secure Payload Embedding",
        font=("Segoe UI", 18, "bold"), fg=ACCENT, bg=BG
    ).pack(pady=15)

    form = tk.Frame(win, bg=PANEL, bd=2, relief="ridge")
    form.pack(padx=20, pady=10, fill="x")

    fields = [
        ("📂 Select Image", 0),
        ("📝 Secret Message", 1),
        ("📧 Sender Email", 2),
        ("🔑 Gmail App Password", 3),
        ("📨 Receiver Email", 4)
    ]

    for label_text, row in fields:
        tk.Label(
            form, text=label_text, bg=PANEL, fg=WHITE,
            font=("Segoe UI", 10, "bold")
        ).grid(row=row, column=0, padx=12, pady=12, sticky="w")

    image_entry = tk.Entry(form, width=48, font=("Segoe UI", 10))
    image_entry.grid(row=0, column=1, padx=5, pady=10)

    message_entry = tk.Entry(form, width=48, font=("Segoe UI", 10))
    message_entry.grid(row=1, column=1, padx=5, pady=10)

    sender_entry = tk.Entry(form, width=48, font=("Segoe UI", 10))
    sender_entry.grid(row=2, column=1, padx=5, pady=10)

    app_password_entry = tk.Entry(
        form, width=48, show="*", font=("Segoe UI", 10)
    )
    app_password_entry.grid(row=3, column=1, padx=5, pady=10)

    receiver_entry = tk.Entry(form, width=48, font=("Segoe UI", 10))
    receiver_entry.grid(row=4, column=1, padx=5, pady=10)

    def browse_image():
        path = filedialog.askopenfilename(
            parent=win,
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")]
        )
        if path:
            image_entry.delete(0, tk.END)
            image_entry.insert(0, path)

    tk.Button(
        form, text="Browse", command=browse_image,
        bg=ACCENT, fg="black", font=("Segoe UI", 9, "bold")
    ).grid(row=0, column=2, padx=8)

    def hide_text():
        image_path = image_entry.get().strip()
        secret_message = message_entry.get().strip()
        sender = sender_entry.get().strip()
        app_password = app_password_entry.get().strip()
        receiver = receiver_entry.get().strip()

        if not all([image_path, secret_message, sender, app_password, receiver]):
            messagebox.showerror("Missing Details", "Please fill in all fields.", parent=win)
            return

        if not os.path.isfile(image_path):
            messagebox.showerror("Image Error", "Selected image does not exist.", parent=win)
            return

        if "@" not in sender or "@" not in receiver:
            messagebox.showerror("Email Error", "Enter valid sender and receiver email addresses.", parent=win)
            return

        save_path = None

        try:
            set_status("🔐 Encrypting message...", 15)

            # Fernet provides authenticated encryption.
            key = Fernet.generate_key()
            cipher = Fernet(key)
            encrypted_message = cipher.encrypt(secret_message.encode("utf-8")).decode("utf-8")

            set_status("🛡️ Preparing image...", 40)

            # Convert the selected image to PNG because LSB output is saved as PNG.
            base_name = os.path.splitext(image_path)[0]
            save_path = base_name + "_encoded.png"

            with Image.open(image_path) as source_image:
                png_image = source_image.convert("RGB")
                temp_png = base_name + "_source_for_lsb.png"
                png_image.save(temp_png, format="PNG")

            try:
                secret_image = lsb.hide(temp_png, encrypted_message)
                secret_image.save(save_path)
            finally:
                if os.path.exists(temp_png):
                    os.remove(temp_png)

            set_status("📧 Sending encoded image and key...", 70)

            email_message = EmailMessage()
            email_message["Subject"] = "Steganography Secret"
            email_message["From"] = sender
            email_message["To"] = receiver
            email_message.set_content(
                "The encoded image is attached.\n\n"
                "Secret Key:\n"
                f"{key.decode('utf-8')}\n\n"
                "Keep this key private. It is required to recover the message."
            )

            with open(save_path, "rb") as image_file:
                email_message.add_attachment(
                    image_file.read(),
                    maintype="image",
                    subtype="png",
                    filename=os.path.basename(save_path)
                )

            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
                smtp.login(sender, app_password)
                smtp.send_message(email_message)

            set_status("✅ Message hidden and email sent successfully.", 100)
            messagebox.showinfo(
                "Completed",
                "Message encrypted and hidden successfully.\n\n"
                f"Encoded image saved at:\n{save_path}\n\n"
                "The encoded image and secret key were emailed to the receiver.",
                parent=win
            )

        except Exception as error:
            set_status("❌ Operation failed.", 0)
            messagebox.showerror(
                "Operation Failed",
                f"{type(error).__name__}: {error}\n\n"
                "Check the image, internet connection, Gmail address and App Password.",
                parent=win
            )

    tk.Button(
        win, text="🚀 Encrypt & Hide Payload", command=hide_text,
        bg=GREEN, fg="white", font=("Segoe UI", 12, "bold"),
        width=30, height=2
    ).pack(pady=18)

    tk.Label(
        win,
        text="Note: Use a Gmail App Password, not your normal Gmail password.",
        bg=BG, fg="#FFD166", font=("Segoe UI", 9)
    ).pack(pady=4)


# -------------------- EXTRACT SECRET MESSAGE --------------------

def open_extract_window():
    win = tk.Toplevel(root)
    win.title("Secure Message Extraction")
    win.geometry("700x370")
    win.configure(bg=BG)
    win.resizable(False, False)

    tk.Label(
        win, text="🔓 Secure Payload Extraction",
        font=("Segoe UI", 18, "bold"), fg=ACCENT, bg=BG
    ).pack(pady=20)

    form = tk.Frame(win, bg=PANEL, bd=2, relief="ridge")
    form.pack(padx=20, pady=15, fill="x")

    tk.Label(
        form, text="📂 Encoded PNG Image", bg=PANEL, fg=WHITE,
        font=("Segoe UI", 10, "bold")
    ).grid(row=0, column=0, padx=12, pady=18, sticky="w")

    image_entry = tk.Entry(form, width=43, font=("Segoe UI", 10))
    image_entry.grid(row=0, column=1, padx=5, pady=18)

    def browse_encoded_image():
        path = filedialog.askopenfilename(
            parent=win,
            filetypes=[("PNG images", "*.png"), ("All files", "*.*")]
        )
        if path:
            image_entry.delete(0, tk.END)
            image_entry.insert(0, path)

    tk.Button(
        form, text="Browse", command=browse_encoded_image,
        bg=ACCENT, fg="black", font=("Segoe UI", 9, "bold")
    ).grid(row=0, column=2, padx=8)

    tk.Label(
        form, text="🔑 Secret Key", bg=PANEL, fg=WHITE,
        font=("Segoe UI", 10, "bold")
    ).grid(row=1, column=0, padx=12, pady=18, sticky="w")

    key_entry = tk.Entry(form, width=43, show="*", font=("Segoe UI", 10))
    key_entry.grid(row=1, column=1, padx=5, pady=18)

    def extract_text():
        image_path = image_entry.get().strip()
        key_text = key_entry.get().strip()

        if not image_path or not key_text:
            messagebox.showerror(
                "Missing Details", "Select the encoded image and enter the secret key.",
                parent=win
            )
            return

        if not os.path.isfile(image_path):
            messagebox.showerror("Image Error", "Selected image does not exist.", parent=win)
            return

        try:
            hidden_message = lsb.reveal(image_path)

            if not hidden_message:
                messagebox.showerror(
                    "No Message", "No hidden message was found in this image.",
                    parent=win
                )
                return

            cipher = Fernet(key_text.encode("utf-8"))
            decrypted_message = cipher.decrypt(
                hidden_message.encode("utf-8")
            ).decode("utf-8")

            messagebox.showinfo("Recovered Secret Message", decrypted_message, parent=win)

        except (InvalidToken, ValueError):
            messagebox.showerror(
                "Decryption Error",
                "The secret key is invalid or the hidden message has been changed.",
                parent=win
            )
        except Exception as error:
            messagebox.showerror(
                "Extraction Error",
                f"{type(error).__name__}: {error}",
                parent=win
            )

    tk.Button(
        win, text="🔍 Extract & Decrypt Payload", command=extract_text,
        bg="#2196F3", fg="white", font=("Segoe UI", 12, "bold"),
        width=30, height=2
    ).pack(pady=20)

    tk.Label(
        win, text="Use the original encoded PNG image and its matching secret key.",
        bg=BG, fg="#00FF99", font=("Segoe UI", 9, "bold")
    ).pack(pady=5)


# -------------------- MAIN DASHBOARD --------------------

def open_main_project():
    global progress, status_label, clock_label, logo_photo

    root.title(APP_TITLE)
    root.geometry("850x700")
    root.resizable(False, False)

    for widget in root.winfo_children():
        widget.destroy()

    root.configure(bg=BG)

    # Optional logo: the app continues even if the logo file is unavailable.
    if os.path.isfile(LOGO_PATH):
        try:
            with Image.open(LOGO_PATH) as logo:
                logo = logo.resize((125, 125))
                logo_photo = ImageTk.PhotoImage(logo)
            logo_label = tk.Label(root, image=logo_photo, bg=BG)
            logo_label.pack(pady=(12, 2))
        except Exception:
            logo_photo = None

    tk.Label(
        root, text="ADVANCED SECURE IMAGE STEGANOGRAPHY",
        font=("Segoe UI", 20, "bold"), fg=ACCENT, bg=BG
    ).pack(pady=12)

    tk.Label(
        root, text="Version 2.0 | Cyber Security Project",
        bg=BG, fg="gray", font=("Segoe UI", 10)
    ).pack()

    dashboard = tk.Frame(root, bg=PANEL, height=70)
    dashboard.pack(pady=18, padx=45, fill="x")

    tk.Label(
        dashboard,
        text="🔒 Secure Communication  |  🛡 Encrypted Message Protection",
        bg=PANEL, fg="#00FF99", font=("Segoe UI", 11, "bold")
    ).pack(pady=20)

    modern_button(root, "📄 Project Info", "#B07AA1", project_info).pack(pady=9)
    modern_button(root, "🔒 Hide Text", GREEN, open_hide_window).pack(pady=9)
    modern_button(root, "🔓 Extract Text", "#2196F3", open_extract_window).pack(pady=9)

    progress = ttk.Progressbar(root, length=400, mode="determinate", maximum=100)
    progress.pack(pady=16)

    clock_label = tk.Label(
        root, bg=BG, fg=ACCENT, font=("Segoe UI", 10)
    )
    clock_label.pack(pady=4)

    status_label = tk.Label(
        root, text="🟢 System Ready", bg=PANEL, fg=WHITE,
        font=("Segoe UI", 10), pady=8
    )
    status_label.pack(side="bottom", fill="x")

    tk.Label(
        root, text="Advanced Image Steganography © 2026",
        bg=BG, fg="gray", font=("Segoe UI", 9)
    ).pack(side="bottom", pady=8)

    update_clock()


# -------------------- LOGIN SCREEN --------------------

def build_login_screen():
    tk.Label(
        root, text="🔐 LOGIN",
        font=("Segoe UI", 22, "bold"), bg=BG, fg=ACCENT
    ).pack(pady=(35, 25))

    tk.Label(root, text="Email", bg=BG, fg=WHITE, font=("Segoe UI", 11)).pack()
    global email_entry, password_entry

    email_entry = tk.Entry(root, width=34, font=("Segoe UI", 11))
    email_entry.pack(pady=8)

    tk.Label(root, text="Password", bg=BG, fg=WHITE, font=("Segoe UI", 11)).pack()
    password_entry = tk.Entry(root, width=34, show="*", font=("Segoe UI", 11))
    password_entry.pack(pady=8)

    tk.Button(
        root, text="Login", command=check_login,
        bg=GREEN, fg="white", font=("Segoe UI", 11, "bold"),
        width=22
    ).pack(pady=(20, 8))

    tk.Button(
        root, text="Register", command=register_user,
        bg="#2196F3", fg="white", font=("Segoe UI", 11, "bold"),
        width=22
    ).pack(pady=5)

    tk.Label(
        root, text="Register first if you do not have an account.",
        bg=BG, fg="gray", font=("Segoe UI", 9)
    ).pack(pady=15)


# -------------------- START APPLICATION --------------------

initialize_database()
build_login_screen()
root.mainloop()
