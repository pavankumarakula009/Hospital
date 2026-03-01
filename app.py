from __future__ import annotations

import os
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "hospital.db"

app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET_KEY", "dev-hospital-secret-key")


TRANSLATIONS = {
    "en": {
        "app_name": "CareBridge Hospital",
        "login": "Login",
        "logout": "Logout",
        "home": "Home",
        "helpline": "Helpline",
        "assistant": "Health Assistant",
        "pharmacy": "Pharmacy",
        "appointments": "Appointments",
        "doctors": "Doctors",
        "search": "Search",
        "welcome": "Welcome",
    },
    "hi": {
        "app_name": "केयरब्रिज अस्पताल",
        "login": "लॉगिन",
        "logout": "लॉगआउट",
        "home": "होम",
        "helpline": "हेल्पलाइन",
        "assistant": "स्वास्थ्य सहायक",
        "pharmacy": "फार्मेसी",
        "appointments": "अपॉइंटमेंट",
        "doctors": "डॉक्टर्स",
        "search": "खोज",
        "welcome": "स्वागत है",
    },
    "te": {
        "app_name": "కేర్‌బ్రిడ్జ్ ఆసుపత్రి",
        "login": "లాగిన్",
        "logout": "లాగౌట్",
        "home": "హోమ్",
        "helpline": "హెల్ప్‌లైన్",
        "assistant": "ఆరోగ్య సహాయకుడు",
        "pharmacy": "ఫార్మసీ",
        "appointments": "అపాయింట్మెంట్స్",
        "doctors": "డాక్టర్లు",
        "search": "శోధన",
        "welcome": "స్వాగతం",
    },
    "ta": {
        "app_name": "CareBridge Maruthuvamanai",
        "login": "Ulnuzhai",
        "logout": "Veliyeru",
        "home": "Mugappu",
        "helpline": "Udhavi",
        "assistant": "Arokiya Udhaviyalar",
        "pharmacy": "Marundhagam",
        "appointments": "Santhippu",
        "doctors": "Maruththuvargal",
        "search": "Thedu",
        "welcome": "Vanakkam",
    },
    "kn": {
        "app_name": "CareBridge Aspatre",
        "login": "Login",
        "logout": "Logout",
        "home": "Home",
        "helpline": "Sahaya",
        "assistant": "Arogya Sahayaka",
        "pharmacy": "Aushadhi Kendra",
        "appointments": "Niyojane",
        "doctors": "Vaidyaru",
        "search": "Huduki",
        "welcome": "Swagata",
    },
    "bn": {
        "app_name": "CareBridge Hospital",
        "login": "Login",
        "logout": "Logout",
        "home": "Home",
        "helpline": "Helpline",
        "assistant": "Shastho Shohayok",
        "pharmacy": "Pharmacy",
        "appointments": "Appointment",
        "doctors": "Doctors",
        "search": "Search",
        "welcome": "Shagotom",
    },
    "ml": {
        "app_name": "CareBridge Aasupathri",
        "login": "Login",
        "logout": "Logout",
        "home": "Home",
        "helpline": "Sahayam",
        "assistant": "Arogya Sahayi",
        "pharmacy": "Pharmacy",
        "appointments": "Appointment",
        "doctors": "Doctors",
        "search": "Search",
        "welcome": "Swagatham",
    },
    "es": {
        "app_name": "Hospital CareBridge",
        "login": "Iniciar",
        "logout": "Salir",
        "home": "Inicio",
        "helpline": "Ayuda",
        "assistant": "Asistente de Salud",
        "pharmacy": "Farmacia",
        "appointments": "Citas",
        "doctors": "Doctores",
        "search": "Buscar",
        "welcome": "Bienvenido",
    },
}

LANGUAGE_LABELS = {
    "en": "EN",
    "hi": "HI",
    "te": "TE",
    "ta": "TA",
    "kn": "KN",
    "bn": "BN",
    "ml": "ML",
    "es": "ES",
}


def make_medicine_image(name: str, color: str) -> str:
    initial = name[0].upper()
    svg = f"""
    <svg xmlns='http://www.w3.org/2000/svg' width='480' height='280' viewBox='0 0 480 280'>
        <defs>
            <linearGradient id='g' x1='0%' y1='0%' x2='100%' y2='100%'>
                <stop offset='0%' stop-color='{color}' />
                <stop offset='100%' stop-color='#ffffff' />
            </linearGradient>
        </defs>
        <rect x='0' y='0' width='480' height='280' fill='url(#g)' />
        <rect x='70' y='50' width='120' height='180' rx='24' fill='#ffffff' opacity='0.9' />
        <rect x='106' y='72' width='48' height='20' rx='8' fill='{color}' />
        <rect x='250' y='72' width='160' height='140' rx='14' fill='#ffffff' opacity='0.9' />
        <text x='330' y='154' text-anchor='middle' font-size='78' fill='{color}' font-family='Segoe UI, Arial'>{initial}</text>
        <text x='240' y='255' text-anchor='middle' font-size='24' fill='#0f172a' font-family='Segoe UI, Arial'>Medicine</text>
    </svg>
    """.strip()
    return f"data:image/svg+xml;utf8,{quote(svg)}"


MEDICINE_CATALOG = [
    {"id": 1, "name": "Paracetamol 500mg", "price": 30, "uses": "Fever and mild pain", "color": "#ef4444"},
    {"id": 2, "name": "Cetirizine", "price": 22, "uses": "Allergy and cold symptoms", "color": "#0ea5e9"},
    {"id": 3, "name": "ORS Sachet", "price": 18, "uses": "Hydration support", "color": "#22c55e"},
    {"id": 4, "name": "Vitamin C Tablets", "price": 55, "uses": "Immunity support", "color": "#f97316"},
    {"id": 5, "name": "Pantoprazole", "price": 40, "uses": "Acidity and gastric discomfort", "color": "#a855f7"},
    {"id": 6, "name": "Azithromycin 500mg", "price": 95, "uses": "Bacterial infection support", "color": "#14b8a6"},
    {"id": 7, "name": "Amoxicillin 250mg", "price": 80, "uses": "Common bacterial infections", "color": "#6366f1"},
    {"id": 8, "name": "Ibuprofen 400mg", "price": 45, "uses": "Pain and inflammation", "color": "#f59e0b"},
    {"id": 9, "name": "Dolo 650", "price": 35, "uses": "High fever and body pain", "color": "#ef4444"},
    {"id": 10, "name": "Metformin 500mg", "price": 90, "uses": "Blood sugar management", "color": "#06b6d4"},
    {"id": 11, "name": "Amlodipine 5mg", "price": 70, "uses": "Blood pressure support", "color": "#3b82f6"},
    {"id": 12, "name": "Atorvastatin 10mg", "price": 120, "uses": "Cholesterol support", "color": "#8b5cf6"},
    {"id": 13, "name": "Omeprazole 20mg", "price": 48, "uses": "Acidity and reflux", "color": "#f97316"},
    {"id": 14, "name": "Domperidone", "price": 50, "uses": "Nausea and vomiting relief", "color": "#84cc16"},
    {"id": 15, "name": "Crocin Advance", "price": 32, "uses": "Fever and headache", "color": "#f43f5e"},
    {"id": 16, "name": "Zincovit", "price": 130, "uses": "Multivitamin support", "color": "#0891b2"},
    {"id": 17, "name": "Calcium + D3", "price": 145, "uses": "Bone health support", "color": "#0d9488"},
    {"id": 18, "name": "Levocetirizine", "price": 28, "uses": "Allergy symptom relief", "color": "#7c3aed"},
    {"id": 19, "name": "Diclofenac Gel", "price": 98, "uses": "Muscle and joint pain", "color": "#ea580c"},
    {"id": 20, "name": "Cough Syrup", "price": 75, "uses": "Dry/wet cough relief", "color": "#16a34a"},
    {"id": 21, "name": "Nasal Spray", "price": 110, "uses": "Nasal congestion relief", "color": "#0284c7"},
    {"id": 22, "name": "Insulin Pen", "price": 650, "uses": "Diabetes insulin support", "color": "#db2777"},
    {"id": 23, "name": "Saline Eye Drops", "price": 60, "uses": "Eye dryness relief", "color": "#4f46e5"},
    {"id": 24, "name": "Antiseptic Liquid", "price": 115, "uses": "Wound and skin cleaning", "color": "#059669"},
    {"id": 25, "name": "Bandage Roll", "price": 35, "uses": "Dressing and support", "color": "#dc2626"},
]

for medicine in MEDICINE_CATALOG:
    medicine["image"] = make_medicine_image(medicine["name"], medicine["color"])


SYMPTOM_GUIDE = {
    "fever": {
        "medicines": ["Paracetamol 500mg", "ORS Sachet", "Vitamin C Tablets"],
        "diet": ["Light khichdi", "Boiled vegetables", "Warm fluids", "Coconut water"],
    },
    "cold": {
        "medicines": ["Cetirizine", "Vitamin C Tablets", "Paracetamol 500mg"],
        "diet": ["Hot soup", "Tulsi ginger tea", "Citrus fruits", "Honey with warm water"],
    },
    "acidity": {
        "medicines": ["Pantoprazole", "ORS Sachet"],
        "diet": ["Banana", "Curd rice", "Avoid spicy/oily food", "Small frequent meals"],
    },
    "headache": {
        "medicines": ["Paracetamol 500mg", "Hydration salts"],
        "diet": ["Hydration", "Dry fruits in moderation", "Avoid long fasting"],
    },
}


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_: object) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialty TEXT NOT NULL,
            availability TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            issue TEXT NOT NULL,
            preferred_date TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(doctor_id) REFERENCES doctors(id)
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            order_items TEXT NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )

    doctor_count = cursor.execute("SELECT COUNT(*) FROM doctors").fetchone()[0]
    if doctor_count == 0:
        doctors = [
            ("Dr. Priya Sharma", "General Physician", "Mon-Sat 9:00 AM - 2:00 PM"),
            ("Dr. Arjun Patel", "Cardiologist", "Mon-Fri 11:00 AM - 5:00 PM"),
            ("Dr. Meena Rao", "Dermatologist", "Tue-Sun 10:00 AM - 3:00 PM"),
            ("Dr. Vikas Gupta", "Pediatrician", "Mon-Sat 8:30 AM - 1:30 PM"),
        ]
        cursor.executemany(
            "INSERT INTO doctors(name, specialty, availability) VALUES (?, ?, ?)", doctors
        )

    db.commit()
    db.close()


def current_user() -> sqlite3.Row | None:
    user_id = session.get("user_id")
    if not user_id:
        return None
    db = get_db()
    return db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_lang() -> str:
    lang = request.args.get("lang") or session.get("lang", "en")
    if lang not in TRANSLATIONS:
        lang = "en"
    session["lang"] = lang
    return lang


@app.context_processor
def inject_globals() -> dict:
    lang = session.get("lang", "en")
    return {
        "t": TRANSLATIONS.get(lang, TRANSLATIONS["en"]),
        "lang": lang,
        "available_languages": LANGUAGE_LABELS,
        "logged_user": current_user(),
    }


@app.route("/")
def index():
    if not current_user():
        return redirect(url_for("login"))
    return redirect(url_for("home"))


@app.route("/set-language/<lang_code>")
def set_language(lang_code: str):
    session["lang"] = lang_code if lang_code in TRANSLATIONS else "en"
    return redirect(request.referrer or url_for("home"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        if not (name and email and password):
            flash("Please fill all fields.", "error")
            return redirect(url_for("register"))
        db = get_db()
        try:
            db.execute(
                "INSERT INTO users(name, email, password) VALUES (?, ?, ?)",
                (name, email, password),
            )
            db.commit()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Email already exists.", "error")
    get_lang()
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?", (email, password)
        ).fetchone()
        if user:
            session["user_id"] = user["id"]
            flash("Login successful.", "success")
            return redirect(url_for("home"))
        flash("Invalid email or password.", "error")
    get_lang()
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You are logged out.", "success")
    return redirect(url_for("login"))


def require_login():
    user = current_user()
    if user is None:
        return redirect(url_for("login"))
    return user


@app.route("/home")
def home():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    lang = get_lang()
    query = request.args.get("q", "").strip().lower()
    db = get_db()
    doctors = db.execute("SELECT * FROM doctors").fetchall()
    filtered_doctors = [
        d
        for d in doctors
        if not query
        or query in d["name"].lower()
        or query in d["specialty"].lower()
        or query in d["availability"].lower()
    ]
    return render_template(
        "home.html", user=user, doctors=filtered_doctors, query=query, lang=lang
    )


@app.route("/helpline")
def helpline():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    get_lang()
    contacts = [
        {"name": "Hospital Emergency", "number": "+91-90000-11111"},
        {"name": "Ambulance", "number": "108"},
        {"name": "Mental Health Support", "number": "+91-90000-22222"},
        {"name": "Pharmacy Support", "number": "+91-90000-33333"},
    ]
    return render_template("helpline.html", contacts=contacts)


@app.route("/doctors")
def doctors():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    get_lang()
    db = get_db()
    docs = db.execute("SELECT * FROM doctors ORDER BY name").fetchall()
    return render_template("doctors.html", doctors=docs)


@app.route("/appointments", methods=["GET", "POST"])
def appointments():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    get_lang()
    db = get_db()
    if request.method == "POST":
        doctor_id = request.form.get("doctor_id")
        issue = request.form.get("issue", "").strip()
        preferred_date = request.form.get("preferred_date", "").strip()
        if not (doctor_id and issue and preferred_date):
            flash("Fill all appointment details.", "error")
            return redirect(url_for("appointments"))
        db.execute(
            """
            INSERT INTO appointments(user_id, doctor_id, issue, preferred_date, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user["id"], doctor_id, issue, preferred_date, datetime.now().isoformat()),
        )
        db.commit()
        flash("Appointment booked successfully.", "success")
        return redirect(url_for("appointments"))

    doctor_list = db.execute("SELECT * FROM doctors ORDER BY name").fetchall()
    user_appts = db.execute(
        """
        SELECT a.id, a.issue, a.preferred_date, a.created_at, d.name as doctor_name, d.specialty
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.user_id = ?
        ORDER BY a.created_at DESC
        """,
        (user["id"],),
    ).fetchall()
    return render_template(
        "appointments.html", doctors=doctor_list, appointments=user_appts
    )


@app.route("/assistant", methods=["GET", "POST"])
def assistant():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    get_lang()
    result = None
    entered_problem = ""
    if request.method == "POST":
        entered_problem = request.form.get("problem", "").strip()
        normalized = entered_problem.lower()
        result = SYMPTOM_GUIDE.get(normalized)
        if not result:
            result = {
                "medicines": [
                    "No exact over-the-counter match found. Consult a doctor from Appointments page."
                ],
                "diet": [
                    "Hydrate well",
                    "Eat light home-cooked meals",
                    "Avoid processed and very oily food",
                ],
            }
    return render_template(
        "assistant.html", result=result, entered_problem=entered_problem
    )


def get_cart():
    if "cart" not in session:
        session["cart"] = {}
    return session["cart"]


@app.route("/pharmacy")
def pharmacy():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    get_lang()
    query = request.args.get("q", "").strip().lower()
    products = [
        p
        for p in MEDICINE_CATALOG
        if not query or query in p["name"].lower() or query in p["uses"].lower()
    ]
    return render_template("pharmacy.html", products=products, query=query)


@app.route("/cart/add/<int:item_id>")
def add_to_cart(item_id: int):
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    cart = get_cart()
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    session.modified = True
    flash("Item added to cart.", "success")
    return redirect(url_for("pharmacy"))


@app.route("/cart")
def cart():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    get_lang()
    cart_data = get_cart()
    items = []
    total = 0
    for product in MEDICINE_CATALOG:
        qty = cart_data.get(str(product["id"]), 0)
        if qty > 0:
            subtotal = qty * product["price"]
            total += subtotal
            items.append({**product, "qty": qty, "subtotal": subtotal})
    return render_template("cart.html", items=items, total=total)


@app.route("/cart/remove/<int:item_id>")
def remove_from_cart(item_id: int):
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    cart_data = get_cart()
    key = str(item_id)
    if key in cart_data:
        del cart_data[key]
        session.modified = True
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    user = require_login()
    if not isinstance(user, sqlite3.Row):
        return user
    get_lang()
    cart_data = get_cart()
    cart_items = []
    total = 0
    for product in MEDICINE_CATALOG:
        qty = cart_data.get(str(product["id"]), 0)
        if qty:
            subtotal = qty * product["price"]
            total += subtotal
            cart_items.append({"name": product["name"], "qty": qty, "subtotal": subtotal})

    if not cart_items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("pharmacy"))

    if request.method == "POST":
        payment_method = request.form.get("payment_method", "").strip()
        if payment_method not in {"UPI", "Card", "NetBanking", "COD"}:
            flash("Choose a valid payment method.", "error")
            return redirect(url_for("checkout"))

        payment_status = "Paid" if payment_method != "COD" else "Cash on Delivery"
        db = get_db()
        db.execute(
            """
            INSERT INTO orders(user_id, order_items, amount, payment_method, payment_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user["id"],
                str(cart_items),
                total,
                payment_method,
                payment_status,
                datetime.now().isoformat(),
            ),
        )
        db.commit()
        session["cart"] = {}
        flash(f"Order placed successfully. Payment status: {payment_status}.", "success")
        return redirect(url_for("pharmacy"))

    return render_template("checkout.html", items=cart_items, total=total)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
