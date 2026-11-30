from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from recommender import RecommendationEngine
from database import init_db, get_db, seed_products
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-development-secret")
engine = RecommendationEngine()
init_db()
seed_products()

def current_user():
    return session.get("user", "guest")

@app.route("/")
def home():
    products = get_db().execute("SELECT * FROM products ORDER BY id").fetchall()
    recs = engine.recommend_for_user(current_user(), limit=4)
    return render_template("index.html", products=products, recommendations=recs, user=current_user())

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        if not username:
            flash("Please enter a username.")
        else:
            session["user"] = username
            flash(f"Welcome, {username}! Your recommendation profile is ready.")
            return redirect(url_for("home"))
    return render_template("register.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "").strip()
    if username:
        session["user"] = username
    return redirect(url_for("home"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_db().execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if not product:
        return "Product not found", 404
    similar = engine.similar_products(product_id, limit=3)
    return render_template("product.html", product=product, similar=similar)

@app.route("/interact/<int:product_id>/<action>", methods=["POST"])
def interact(product_id, action):
    if action not in ("view", "like", "buy"):
        return jsonify({"error": "Invalid action"}), 400
    db = get_db()
    exists = db.execute("SELECT id FROM products WHERE id=?", (product_id,)).fetchone()
    if not exists:
        return jsonify({"error": "Product not found"}), 404
    db.execute("INSERT INTO interactions(username, product_id, action) VALUES (?, ?, ?)",
               (current_user(), product_id, action))
    db.commit()
    engine.refresh()
    return jsonify({"ok": True, "message": "Preference recorded. Recommendations updated."})

@app.route("/admin")
def admin():
    db = get_db()
    product_count = db.execute("SELECT COUNT(*) n FROM products").fetchone()["n"]
    interaction_count = db.execute("SELECT COUNT(*) n FROM interactions").fetchone()["n"]
    users = db.execute("SELECT COUNT(DISTINCT username) n FROM interactions").fetchone()["n"]
    actions = db.execute("SELECT action, COUNT(*) n FROM interactions GROUP BY action").fetchall()
    return render_template("admin.html", product_count=product_count,
                           interaction_count=interaction_count, users=users, actions=actions)

@app.route("/api/recommendations")
def api_recommendations():
    return jsonify(engine.recommend_for_user(current_user(), limit=8))

@app.route("/api/train", methods=["POST"])
def train():
    result = engine.train()
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
