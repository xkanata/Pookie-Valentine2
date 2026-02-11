from flask import Flask, render_template, session, redirect, url_for, request, jsonify
from pathlib import Path

app = Flask(__name__)

# --- Secret Key für Sessions ---
secret_path = Path(__file__).with_name("secret_key.txt")
app.secret_key = secret_path.read_text(encoding="utf-8").strip()

MAX_LEVEL = 7

# ===============================
# ✨ PERSONAL SETTINGS
# ===============================

HER_NAME = "My Love"

# ---------- LEVEL 1 (Character Captcha) ----------
LEVEL1_PROMPT = "Select your favorites 😌 (3 correct)"

LEVEL1_CHOICES = [
    {"id": "elysia", "label": "Elysia", "img": "level1/elysia.jpg"},
    {"id": "batman", "label": "Batman", "img": "level1/batman.jpg"},
    {"id": "seele", "label": "Seele", "img": "level1/seele.jpg"},

    {"id": "goku", "label": "Goku", "img": "level1/goku.jpg"},
    {"id": "naruto", "label": "Naruto", "img": "level1/naruto.jpg"},
    {"id": "ezreal", "label": "Ezreal", "img": "level1/ezreal.jpg"},
    {"id": "adventurine", "label": "Adventurine", "img": "level1/adventurine.jpg"},
    {"id": "ryze", "label": "Ryze", "img": "level1/ryze.jpg"},
    {"id": "chad", "label": "Chad", "img": "level1/chad.jpg"},
]

# Jetzt Liste statt ein Wert
LEVEL1_CORRECT_IDS = ["elysia", "batman", "seele"]


# ---------- LEVEL 3 ----------
SCRAMBLE_ANSWER = "Kitten"

# ---------- LEVEL 6 ----------
INSIDE_JOKE = "pancakes"

# =====================================


def current_level():
    return int(session.get("level", 0))


def set_level(n):
    session["level"] = n


@app.route("/")
def home():
    if "level" not in session:
        set_level(0)
    return render_template("index.html",
                           her_name=HER_NAME,
                           level=current_level(),
                           max_level=MAX_LEVEL)


@app.route("/reset", methods=["POST"])
def reset():
    session.clear()
    set_level(0)
    return redirect(url_for("home"))


@app.route("/level/<int:n>")
def level(n):
    lvl = current_level()

    # verhindert überspringen
    if n != lvl and n != lvl + 1:
        if lvl >= MAX_LEVEL:
            return redirect(url_for("final"))
        return redirect(url_for("level", n=max(1, lvl)))

    if n == lvl + 1:
        set_level(n)

    ctx = dict(
        her_name=HER_NAME,
        level=current_level(),
        max_level=MAX_LEVEL,

        # Level 1
        level1_prompt=LEVEL1_PROMPT,
        level1_choices=LEVEL1_CHOICES,
        level1_correct_ids=list(LEVEL1_CORRECT_IDS),

        # Level 3
        scramble_answer=SCRAMBLE_ANSWER,

        # Level 6
        inside_joke=INSIDE_JOKE,
    )

    templates = {
        1: "level1.html",
        2: "level2.html",
        3: "level3.html",
        4: "level4.html",
        5: "level5.html",
        6: "level6.html",
        7: "level7.html",
    }

    if n not in templates:
        return redirect(url_for("home"))

    return render_template(templates[n], **ctx)


@app.route("/final")
def final():
    if current_level() < MAX_LEVEL:
        return redirect(url_for("level", n=current_level() + 1))

    return render_template("final.html",
                           her_name=HER_NAME,
                           level=current_level(),
                           max_level=MAX_LEVEL)


@app.route("/api/complete", methods=["POST"])
def complete():
    data = request.get_json()
    lvl = current_level()

    if int(data.get("level", 0)) != lvl:
        return jsonify({"ok": False})

    if lvl >= MAX_LEVEL:
        return jsonify({"ok": True, "next": url_for("final")})

    return jsonify({"ok": True, "next": url_for("level", n=lvl + 1)})


if __name__ == "__main__":
    app.run(debug=True)
