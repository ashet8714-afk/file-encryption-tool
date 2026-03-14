# File Encryption Tool - Hybrid Desktop & Web App

A secure file encryption/decryption tool that works with **any file type** (text, images, PDFs, videos, etc.). Available as both a desktop app and a web application.

## Features

- ✅ **Login/Register** — Users must register and login
- ✅ **Unique usernames** — No duplicate usernames
- ✅ **Admin panel** — Admin can grant/revoke user access
- ✅ **No password recovery** — Lost password = lost access (by design)
- ✅ Encrypt/decrypt any file type (text, binary, images, PDFs, videos)
- ✅ Modern desktop GUI (CustomTkinter)
- ✅ Web interface (Flask)
- ✅ Secure Fernet encryption with PBKDF2 key derivation
- ✅ Preserves original file extensions
- ✅ Numeric key support

## Project Structure

```
project/
├── main.py                 # Desktop app (CustomTkinter)
├── app.py                  # Web app (Flask)
├── encryption_engine.py    # Shared encryption functions
├── auth.py                 # Login, register, password hashing
├── database.py             # SQLite user storage (users.db)
├── templates/
│   ├── index.html         # Main app (encrypt/decrypt)
│   ├── login.html         # Login page
│   ├── register.html      # Register page
│   └── admin.html         # Admin panel (grant/revoke access)
├── run_desktop.bat        # Launch desktop app
└── run_web.bat            # Launch web app
```

## Installation

### Required Packages

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install customtkinter flask cryptography bcrypt
```

## Default Admin (first run only)

On first run, a default admin account is created:
- **Username:** admin
- **Password:** admin123

**Change this password** after first login. Use the admin panel to grant/revoke access for other users.

## Usage

### Desktop App

**Option 1:** Double-click `run_desktop.bat`

**Option 2:** Run from command line:
```bash
python main.py
```

### Web App

**Option 1:** Double-click `run_web.bat`

**Option 2:** Run from command line:
```bash
python app.py
```

Then open your browser and go to: **http://127.0.0.1:5000**

## How It Works

1. **Register** (new users) or **Login** (existing users)
2. **Select a file** - Choose any file type (text, image, PDF, video, etc.)
3. **Enter numeric key** - Enter a number as your encryption key
4. **Encrypt/Decrypt** - Click the appropriate button
5. **Download** - (Web app) Download the processed file

### Admin

- Admins see an **Admin** button in the app
- Grant or revoke access for users (revoked users cannot login)

## File Naming

- **Encryption:** `file.pdf` → `file_encrypted.pdf`
- **Decryption:** `file_encrypted.pdf` → `file_decrypted.pdf`

## Security

- **bcrypt** password hashing (no plain-text storage)
- **SQLite** database (`users.db`) for user data
- **Fernet** (symmetric encryption) for files
- **PBKDF2** key derivation (100,000 iterations)
- Binary-safe encryption (works with all file types)
- **No password recovery** — if a user forgets their password, they lose access

## Notes

- Both apps share the same encryption engine (`encryption_engine.py`)
- Desktop app uses CustomTkinter for modern UI
- Web app uses Flask with a responsive HTML interface
- Encrypted/decrypted files are saved in the same directory as the original file
- Web app temporarily stores files in the `uploads/` folder

## Troubleshooting

**Desktop app won't start:**
- Make sure `customtkinter` is installed: `pip install customtkinter`

**Web app won't start:**
- Make sure `flask` is installed: `pip install flask`
- Check if port 5000 is already in use

**Encryption/Decryption fails:**
- Make sure you're using the same numeric key for encryption and decryption
- Check that the file isn't corrupted or empty

**Login issues:**
- Default admin: username=`admin`, password=`admin123`
- If you forgot your password, you lose access (by design)
- Admin can grant/revoke access for other users
