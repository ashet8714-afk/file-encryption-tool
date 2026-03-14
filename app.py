"""
Flask web application for file encryption/decryption.
Requires login. Admin can grant/revoke user access.
Run with: python app.py
Access at: http://127.0.0.1:5000
"""
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, session
import os
import secrets
from werkzeug.utils import secure_filename
from functools import wraps

from encryption_engine import encrypt_file, decrypt_file
from auth import login, register, admin_set_access
from database import init_db, get_all_users

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500MB

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return wrap


def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login_page"))
        if session["user"].get("role") != "admin":
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return wrap


# ---- Auth routes ----

@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "GET":
        if "user" in session:
            return redirect(url_for("index"))
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if not username or not password:
        return render_template("login.html", error="Enter username and password.")
    success, msg, user = login(username, password)
    if success:
        session["user"] = user
        return redirect(url_for("index"))
    return render_template("login.html", error=msg)


@app.route("/register", methods=["GET", "POST"])
def register_page():
    if request.method == "GET":
        if "user" in session:
            return redirect(url_for("index"))
        return render_template("register.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if not username or not password:
        return render_template("register.html", error="Enter username and password.")
    success, msg = register(username, password)
    if success:
        return redirect(url_for("login_page", registered=1))
    return render_template("register.html", error=msg)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login_page"))


# ---- Main app (login required) ----

@app.route("/")
@login_required
def index():
    return render_template("index.html", user=session["user"])


@app.route("/encrypt", methods=["POST"])
@login_required
def encrypt():
    try:
        if "file" not in request.files:
            return jsonify({"success": False, "message": "No file provided"})
        file = request.files["file"]
        key_str = request.form.get("key", "")
        if file.filename == "":
            return jsonify({"success": False, "message": "No file selected"})
        if not key_str.isdigit():
            return jsonify({"success": False, "message": "Key must be a number"})

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        key_number = int(key_str)
        success, message = encrypt_file(filepath, key_number)

        if success:
            base_name, ext = os.path.splitext(filename)
            encrypted_filename = base_name + "_encrypted" + ext
            encrypted_filepath = os.path.join(app.config["UPLOAD_FOLDER"], encrypted_filename)
            if not os.path.exists(encrypted_filepath):
                orig_dir = os.path.dirname(filepath)
                orig_enc = os.path.join(orig_dir, encrypted_filename)
                if os.path.exists(orig_enc):
                    os.rename(orig_enc, encrypted_filepath)
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({"success": True, "message": f"File encrypted: {encrypted_filename}", "filename": encrypted_filename})
        else:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({"success": False, "message": message})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route("/decrypt", methods=["POST"])
@login_required
def decrypt():
    try:
        if "file" not in request.files:
            return jsonify({"success": False, "message": "No file provided"})
        file = request.files["file"]
        key_str = request.form.get("key", "")
        if file.filename == "":
            return jsonify({"success": False, "message": "No file selected"})
        if not key_str.isdigit():
            return jsonify({"success": False, "message": "Key must be a number"})

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        key_number = int(key_str)
        success, message = decrypt_file(filepath, key_number)

        if success:
            base_name, ext = os.path.splitext(filename)
            if base_name.endswith("_encrypted"):
                base_name = base_name[:-10]
            decrypted_filename = base_name + "_decrypted" + ext
            decrypted_filepath = os.path.join(app.config["UPLOAD_FOLDER"], decrypted_filename)
            if not os.path.exists(decrypted_filepath):
                orig_dir = os.path.dirname(filepath)
                orig_dec = os.path.join(orig_dir, decrypted_filename)
                if os.path.exists(orig_dec):
                    os.rename(orig_dec, decrypted_filepath)
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({"success": True, "message": f"File decrypted: {decrypted_filename}", "filename": decrypted_filename})
        else:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({"success": False, "message": message})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route("/download/<filename>")
@login_required
def download(filename):
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], secure_filename(filename))
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({"error": "File not found"}), 404


# ---- Admin (admin only) ----

@app.route("/admin")
@admin_required
def admin_page():
    users = get_all_users()
    return render_template("admin.html", user=session["user"], users=users)


@app.route("/admin/set-access", methods=["POST"])
@admin_required
def admin_set_access_route():
    try:
        data = request.get_json() or {}
        user_id = int(data.get("user_id", 0))
        grant = data.get("grant", True)
        ok, msg = admin_set_access(user_id, grant)
        return jsonify({"success": ok, "message": msg})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


if __name__ == "__main__":
    init_db()
    print("\n" + "=" * 50)
    print("🔐 File Encryption Web App")
    print("=" * 50)
    print("Access at: http://127.0.0.1:5000")
    print("Default admin: username=admin, password=admin123")
    print("Change default admin password after first login!")
    print("=" * 50 + "\n")
    app.run(debug=True, host="127.0.0.1", port=5000)
