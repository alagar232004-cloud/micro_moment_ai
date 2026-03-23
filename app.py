import pymysql
import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename
import re

app = Flask(__name__)
app.secret_key = "7d441f27d441f27567d441f2b6176a"

UPLOAD_FOLDER = "static/uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="Micro_Moment_AI",
        charset="utf8",
        cursorclass=pymysql.cursors.DictCursor
    )

def clean_text(text):
    text = text.lower()
    text = re.sub(r"#", " ", text)
    text = re.sub(r"[^a-z0-9\s]", "", text)
    return text

def detect_category_from_text(description, hashtags):
    text = clean_text(f"{description} {hashtags}")

    category_keywords = {

        "bike": [
            "bike", "biker", "rider", "helmet", "motorcycle",
            "royal enfield", "enfield", "bullet", "classic",
            "ktm", "rc", "duke",
            "yamaha", "r15", "mt",
            "honda", "cb", "cbr",
            "pulsar", "bajaj",
            "apache", "tvs",
            "suzuki", "gixxer",
            "kawasaki", "ninja",
            "bmw", "harley",
            "mileage", "engine", "cc", "exhaust", "ride", "roadtrip"
        ],

        "fashion": [
            "fashion", "outfit", "dress", "dresses", "shirt", "tshirt",
            "jeans", "pants", "trousers", "skirt", "kurti", "saree",
            "lehenga", "ethnic", "traditional", "western",
            "style", "styling", "ootd",
            "clothing", "apparel",
            "footwear", "shoes", "heels", "sneakers",
            "jacket", "hoodie", "coat",
            "makeup", "accessories", "watch", "handbag"
        ],

        "car": [
            "car", "cars", "automobile", "vehicle",
            "sedan", "suv", "hatchback",
            "bmw", "audi", "mercedes", "benz",
            "toyota", "hyundai", "kia", "skoda",
            "tata", "mahindra",
            "engine", "horsepower", "mileage",
            "driving", "road", "highway"
        ],

        "realestate": [
            "house", "home", "flat", "apartment",
            "villa", "plot", "land",
            "rent", "sale", "buy",
            "property", "realestate",
            "interior", "furniture", "sofa",
            "kitchen", "bedroom", "livingroom"
        ],

        "beauty": [
            "beauty", "skincare", "makeup",
            "lipstick", "foundation", "eyeliner",
            "cream", "serum", "facewash",
            "glow", "facial", "spa",
            "salon", "cosmetics", "haircare"
        ],

        "education": [
            "education", "study", "learning",
            "college", "school", "university",
            "exam", "results", "degree",
            "course", "training", "tutorial",
            "onlineclass", "assignment",
            "coding", "programming", "python", "java"
        ],

        "business": [
            "business", "startup", "entrepreneur",
            "company", "brand", "branding",
            "marketing", "sales", "revenue",
            "profit", "investment",
            "client", "customer", "growth"
        ],

        "finance": [
            "money", "finance", "income",
            "salary", "job", "career",
            "investment", "stocks", "sharemarket",
            "crypto", "bitcoin", "trading",
            "bank", "loan", "emi", "insurance"
        ],

        "parenting": [
            "baby", "child", "kids",
            "parenting", "motherhood", "fatherhood",
            "newborn", "pregnancy",
            "toys", "schoolkids",
            "babycare", "diapers"
        ],

        "sports": [
            "sports", "game", "match",
            "cricket", "ipl", "football",
            "soccer", "kabaddi",
            "badminton", "tennis",
            "stadium", "tournament",
            "player", "team", "score"
        ],

        "shopping": [
            "shopping", "shop", "store",
            "online", "ecommerce",
            "sale", "discount", "offer",
            "deal", "buy", "purchase",
            "amazon", "flipkart", "myntra"
        ],

        "health": [
            "health", "healthy",
            "hospital", "doctor", "clinic",
            "medicine", "medical",
            "wellness", "care",
            "checkup", "treatment"
        ],

        "festival": [
            "festival", "celebration",
            "diwali", "pongal", "holi",
            "christmas", "eid",
            "gift", "gifts", "surprise",
            "decoration", "lights"
        ],

        "photography": [
            "photography", "photo",
            "photoshoot", "portrait",
            "weddingphotography",
            "camera", "dslr",
            "editing", "lightroom",
            "cinematic"
        ],

        "food": [
            "food", "foodie", "foodporn", "hungry",
            "pizza", "burger", "biryani", "rice", "noodles",
            "cake", "pastry", "dessert", "icecream", "sweet",
            "restaurant", "hotel", "cafe", "bakery",
            "breakfast", "lunch", "dinner", "meal",
            "snacks", "streetfood", "fastfood",
            "chicken", "mutton", "fish", "veg", "nonveg",
            "spicy", "taste", "delicious", "yummy"
        ],

        "travel": [
            "travel", "travelling", "trip", "vacation", "holiday",
            "journey", "tour", "explore",
            "beach", "mountain", "hill", "forest",
            "hotel", "resort", "homestay",
            "flight", "train", "bus",
            "roadtrip", "backpacking",
            "adventure", "trek", "hiking"
        ],

        "electronics": [
            "mobile", "smartphone", "iphone", "android",
            "laptop", "pc", "computer",
            "camera", "dslr", "mirrorless",
            "gadgets", "technology", "tech",
            "headphones", "earbuds", "airpods",
            "smartwatch", "tablet",
            "gaming", "console", "playstation", "xbox"
        ],

        "fitness": [
            "fitness", "gym", "workout", "exercise",
            "training", "cardio", "yoga",
            "bodybuilding", "muscle", "strength",
            "weightloss", "fatloss",
            "protein", "diet", "healthy"
        ],

        "gaming": [
            "gaming", "gamer", "videogame",
            "pubg", "bgmi", "freefire",
            "valorant", "csgo",
            "playstation", "ps5", "xbox",
            "pcgaming", "mobilegaming"
        ],

        "entertainment": [
            "movie", "film", "cinema",
            "music", "song", "songs",
            "dance", "reels", "shorts",
            "actor", "actress", "celebrity",
            "netflix", "amazonprime", "hotstar"
        ],
        "home": [
            "home", "house", "living",
            "interior", "decor", "decoration",
            "furniture", "sofa", "chair", "table",
            "bed", "mattress", "curtain",
            "wallart", "lighting", "lamp"
        ],
        "pets": [
            "pet", "pets", "dog", "dogs", "puppy",
            "cat", "cats", "kitten",
            "parrot", "bird", "fish",
            "petcare", "vet", "veterinary",
            "petfood", "training"
        ],
        "jobs": [
            "job", "jobs", "hiring", "vacancy",
            "career", "recruitment",
            "interview", "resume", "cv",
            "fresher", "experience",
            "internship", "workfromhome"
        ],
        "medical": [
            "medical", "hospital", "clinic",
            "doctor", "nurse", "patient",
            "surgery", "operation",
            "medicine", "tablet", "injection",
            "diagnosis", "treatment"
        ],
        "skills": [
            "skill", "skills", "upskill", "reskill",
            "training", "certification",
            "softskills", "communication",
            "leadership", "personalitydevelopment"
        ],
        "industry": [
            "factory", "manufacturing", "industry",
            "production", "machinery",
            "equipment", "industrial",
            "automation", "plant"
        ],
        "agriculture": [
            "agriculture", "farming", "farmer",
            "crop", "crops", "harvest",
            "soil", "irrigation",
            "tractor", "fertilizer",
            "organic", "pesticide"
        ],
        "construction": [
            "construction", "building",
            "cement", "bricks", "sand",
            "contractor", "architecture",
            "site", "civil", "engineer"
        ],
        "gifts": [
            "gift", "gifts", "present",
            "handmade", "custom",
            "craft", "art", "diy",
            "surprise", "personalized"
        ],
        "environment": [
            "environment", "nature",
            "green", "eco", "ecosystem",
            "sustainability", "recycle",
            "plasticfree", "saveearth",
            "climate"
        ],
        "spiritual": [
            "spiritual", "god", "temple",
            "church", "mosque",
            "prayer", "pooja",
            "devotional", "faith",
            "bhajan", "mantra"
        ],
        "logistics": [
            "logistics", "transport",
            "delivery", "shipping",
            "courier", "warehouse",
            "supplychain", "freight",
            "truck", "loading"
        ],
        "cooking": [
            "cooking", "recipe", "recipes",
            "homemade", "kitchen",
            "chef", "cook",
            "ingredients", "spices",
            "baking", "fried", "grilled"
        ],
        "luxury": [
            "luxury", "premium", "highend",
            "exclusive", "designer",
            "luxurylife", "rich",
            "expensive", "elite"
        ],
        "government": [
            "government", "govt",
            "scheme", "policy",
            "subsidy", "yojana",
            "aadhar", "pan",
            "ration", "publicservice"
        ],
        "legal": [
            "law", "legal",
            "court", "judge",
            "advocate", "lawyer",
            "case", "petition",
            "rights", "justice"
        ],
        "banking": [
            "bank", "banking",
            "account", "savings",
            "currentaccount",
            "upi", "gpay", "phonepe", "paytm",
            "transaction", "payment"
        ],
        "freelancing": [
            "freelance", "freelancer",
            "remote", "workfromhome",
            "gig", "clientwork",
            "projectbased", "contract",
            "upwork", "fiverr"
        ],
        "influencer": [
            "influencer", "contentcreator",
            "creator", "reels",
            "shortvideo", "viral",
            "followers", "engagement",
            "instafamous"
        ],
        "news": [
            "news", "breaking",
            "headline", "update",
            "currentaffairs",
            "trending", "report",
            "media", "journalism"
        ],
        "services": [
            "service", "services",
            "repair", "fix",
            "maintenance", "installation",
            "technician", "mechanic",
            "plumber", "electrician"
        ],
        "events": [
            "event", "events",
            "show", "concert",
            "function", "party",
            "wedding", "reception",
            "conference", "expo"
        ],
        "hospitality": [
            "hospitality", "hotel",
            "resort", "lodge",
            "roomservice", "stay",
            "guest", "booking",
            "checkin", "checkout"
        ],
        "science": [
            "science", "research",
            "experiment", "laboratory",
            "innovation", "discovery",
            "physics", "chemistry",
            "biology"
        ],
        "space": [
            "space", "astronomy",
            "nasa", "isro",
            "satellite", "rocket",
            "mars", "moon",
            "galaxy", "universe"
        ],
        "hobbies": [
            "hobby", "hobbies",
            "craft", "handcraft",
            "painting", "drawing",
            "sketch", "artwork",
            "creative"
        ],
        "productivity": [
            "productivity", "focus",
            "timemanagement",
            "goals", "planning",
            "routine", "habits",
            "selfimprovement"
        ],
        "startup": [
            "startup", "founder",
            "innovation", "ideation",
            "pitch", "funding",
            "incubator", "accelerator",
            "venturecapital"
        ],

    }

    scores = {}

    for category, keywords in category_keywords.items():
        score = 0
        for keyword in keywords:
            if keyword in text:
                score += 1
        scores[category] = score

    best_category = max(scores, key=scores.get)

    return best_category if scores[best_category] > 0 else "general"

@app.route("/")
def index():
    return render_template("index.html")

#-------------------------------------------ADMIN----------------------------------------------

@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin":
            session["admin"] = True
            flash("Login successful!", "success")
            return redirect(url_for("admin_home"))
        else:
            flash("Invalid username or password", "danger")

    return render_template("admin_login.html")

@app.route("/admin_home")
def admin_home():
    return render_template("admin_home.html")

@app.route("/admin_view_user")
def admin_view_user():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users")
    users = cur.fetchall()

    conn.close()
    return render_template("admin_view_user.html", users=users)

#-------------------------------------------USER----------------------------------------------

@app.route("/user_register", methods=["GET", "POST"])
def user_register():
    if request.method == "POST":
        name = request.form["name"]
        username = request.form["username"]
        age = request.form["age"]
        contact = request.form["contact"]
        email = request.form["email"]
        gender = request.form["gender"]
        address = request.form["address"]
        password = request.form["password"]

        picture = request.files["picture"]
        filename = secure_filename(picture.filename)
        picture.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        try:
            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO users
                (name, username, age, contact, email, gender, address, password, picture)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                name,
                username,
                age,
                contact,
                email,
                gender,
                address,
                password,
                filename
            ))

            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("user_login"))

        except pymysql.err.IntegrityError:
            flash("Username or Email already exists!", "danger")

        finally:
            conn.close()

    return render_template("user_register.html")

@app.route("/user_login", methods=["GET", "POST"])
def user_login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT * FROM users
            WHERE email=%s AND password=%s
        """, (email, password))

        user = cur.fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash("Login successful!", "success")
            return redirect(url_for("user_home"))
        else:
            flash("Invalid email or password", "danger")

    return render_template("user_login.html")

@app.route("/user_home")
def user_home():
    return render_template("user_home.html")

@app.route("/user_add_post", methods=["GET", "POST"])
def user_add_post():
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    if request.method == "POST":
        description = request.form["description"]
        hashtags = request.form["hashtags"]
        media = request.files["media"]

        if media:
            filename = secure_filename(media.filename)
            media_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            media.save(media_path)

            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                media_type = "image"
            else:
                media_type = "video"

            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO posts (user_id, description, hashtags, media, media_type)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                session["user_id"],
                description,
                hashtags,
                filename,
                media_type
            ))

            conn.commit()
            conn.close()

            flash("Post uploaded successfully!", "success")
            return redirect(url_for("user_add_post"))

    return render_template("user_add_post.html")

@app.route("/user_post")
def user_post():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM posts
        WHERE user_id=%s
        ORDER BY created_at DESC
    """, (session["user_id"],))
    posts = cur.fetchall()
    conn.close()
    return render_template("user_post.html", posts=posts)

@app.route("/user_view_post")
def user_view_post():
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT 
    posts.*,
    users.name,
    users.username,
    users.picture,

    COUNT(DISTINCT likes.id) AS like_count,
    COUNT(DISTINCT comments.id) AS comment_count,

    CASE 
        WHEN ul.user_id IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS liked

FROM posts
JOIN users ON posts.user_id = users.id

LEFT JOIN likes 
    ON likes.post_id = posts.id

LEFT JOIN comments 
    ON comments.post_id = posts.id

LEFT JOIN likes ul 
    ON ul.post_id = posts.id 
    AND ul.user_id = %s

WHERE posts.user_id != %s
GROUP BY posts.id, users.id, ul.user_id
ORDER BY posts.created_at DESC

    """, (session["user_id"], session["user_id"]))

    posts = cur.fetchall()
    conn.close()

    return render_template("user_view_post.html", posts=posts)

@app.route("/api/post/<int:post_id>")
def post_preview(post_id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT posts.*, users.name, users.username, users.picture
        FROM posts
        JOIN users ON posts.user_id = users.id
        WHERE posts.id=%s
    """, (post_id,))
    post = cur.fetchone()

    if not post:
        conn.close()
        return "Post not found", 404

    category = detect_category_from_text(
        post["description"],
        post["hashtags"]
    )

    cur.execute("""
        SELECT ads.*, productions.name AS production_name
        FROM ads
        JOIN productions ON ads.production_id = productions.id
        WHERE ads.category=%s
        ORDER BY ads.created_at DESC
        LIMIT 3
    """, (category,))
    ads = cur.fetchall()

    cur.execute("""
        SELECT comments.*, users.name
        FROM comments
        JOIN users ON comments.user_id = users.id
        WHERE post_id=%s
        ORDER BY created_at DESC
    """, (post_id,))
    comments = cur.fetchall()

    conn.close()

    return render_template(
        "partials/post_preview.html",
        post=post,
        comments=comments,
        ads=ads,
        category=category
    )

@app.route("/api/comment/<int:post_id>", methods=["POST"])
def api_comment(post_id):
    if "user_id" not in session:
        return jsonify({"success": False}), 401

    data = request.get_json()
    comment = data.get("comment")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO comments (user_id, post_id, comment)
        VALUES (%s, %s, %s)
    """, (session["user_id"], post_id, comment))

    conn.commit()
    conn.close()

    return jsonify({"success": True})

@app.route("/like_post/<int:post_id>")
def like_post(post_id):
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT * FROM likes
        WHERE user_id=%s AND post_id=%s
    """, (session["user_id"], post_id))

    if not cur.fetchone():
        cur.execute("""
            INSERT INTO likes (user_id, post_id)
            VALUES (%s, %s)
        """, (session["user_id"], post_id))
        conn.commit()

    conn.close()
    return redirect(url_for("user_view_post"))

@app.route("/toggle_like/<int:post_id>")
def toggle_like(post_id):
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT * FROM likes
        WHERE user_id=%s AND post_id=%s
    """, (session["user_id"], post_id))

    liked = cur.fetchone()

    if liked:
        cur.execute("""
            DELETE FROM likes
            WHERE user_id=%s AND post_id=%s
        """, (session["user_id"], post_id))
    else:
        cur.execute("""
            INSERT INTO likes (user_id, post_id)
            VALUES (%s, %s)
        """, (session["user_id"], post_id))

    conn.commit()
    conn.close()

    return redirect(url_for("user_view_post"))

@app.route("/post/<int:post_id>", methods=["GET", "POST"])
def view_post(post_id):
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT posts.*, users.name
        FROM posts
        JOIN users ON posts.user_id = users.id
        WHERE posts.id=%s
    """, (post_id,))
    post = cur.fetchone()

    if request.method == "POST":
        comment = request.form["comment"]
        cur.execute("""
            INSERT INTO comments (user_id, post_id, comment)
            VALUES (%s, %s, %s)
        """, (session["user_id"], post_id, comment))
        conn.commit()

    cur.execute("""
        SELECT comments.*, users.name
        FROM comments
        JOIN users ON comments.user_id = users.id
        WHERE post_id=%s
        ORDER BY created_at DESC
    """, (post_id,))
    comments = cur.fetchall()

    conn.close()
    return render_template("view_post.html", post=post, comments=comments)

@app.route("/user_view_ads")
def user_view_ads():
    if "user_id" not in session:
        return redirect(url_for("user_login"))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT posts.description, posts.hashtags
        FROM posts

        LEFT JOIN likes ON likes.post_id = posts.id
        LEFT JOIN comments ON comments.post_id = posts.id

        WHERE likes.user_id = %s
           OR comments.user_id = %s
           OR posts.user_id = %s
    """, (
        session["user_id"],
        session["user_id"],
        session["user_id"]
    ))

    interactions = cur.fetchall()

    category_count = {}

    for post in interactions:
        category = detect_category_from_text(
            post["description"],
            post["hashtags"]
        )
        category_count[category] = category_count.get(category, 0) + 1

    if category_count:
        top_category = max(category_count, key=category_count.get)
    else:
        top_category = "general"

    cur.execute("""
        SELECT ads.*, productions.name AS production_name
        FROM ads
        JOIN productions ON ads.production_id = productions.id
        WHERE ads.category = %s
        ORDER BY ads.created_at DESC
    """, (top_category,))

    ads = cur.fetchall()
    conn.close()

    return render_template(
        "user_view_ads.html",
        ads=ads,
        category=top_category
    )

#-------------------------------------------PRODUCTION_OWNER--------------------------------------

@app.route("/production_register", methods=["GET", "POST"])
def production_register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        contact = request.form["contact"]
        username = request.form["username"]
        password = request.form["password"]

        photo = request.files["photo"]
        filename = secure_filename(photo.filename)
        photo.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        try:
            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO productions
                (name, email, contact, photo, username, password)
                VALUES (%s,%s,%s,%s,%s,%s)
            """, (name, email, contact, filename, username, password))

            conn.commit()
            flash("Production registration successful!", "success")
            return redirect(url_for("production_login"))

        except pymysql.err.IntegrityError:
            flash("Email or Username already exists!", "danger")

        finally:
            conn.close()

    return render_template("production_register.html")

@app.route("/production_login", methods=["GET", "POST"])
def production_login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT * FROM productions
            WHERE email = %s AND password = %s
        """, (email, password))

        production = cur.fetchone()
        conn.close()

        if production:
            session["production_id"] = production["id"]
            session["production_name"] = production["name"]

            flash("Login successful!", "success")
            return redirect(url_for("production_home"))
        else:
            flash("Invalid email or password!", "danger")
            return redirect(url_for("production_login"))

    return render_template("production_login.html")

@app.route("/production_home")
def production_home():
    return render_template("production_home.html")

@app.route("/production_add_ads", methods=["GET", "POST"])
def production_add_ads():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        category = request.form["category"]

        image = request.files["image"]
        filename = secure_filename(image.filename)
        image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO ads (production_id, title, description, image, category)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            session["production_id"],
            title,
            description,
            filename,
            category
        ))

        conn.commit()
        conn.close()

        flash("Ad added successfully!", "success")
        return redirect(url_for("production_home"))

    return render_template("production_add_ads.html")

if __name__ == "__main__":
    app.run(debug=True,host="0.0.0.0")