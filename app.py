from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import re
import secrets

from werkzeug.security import generate_password_hash, check_password_hash


# ==========================================================
# FLASK APPLICATION
# ==========================================================

app = Flask(__name__)
app.secret_key = "linguaquest-secret-key"


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

def get_db_connection():

    connection = sqlite3.connect("database.db")

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================================
# CREATE / UPDATE DATABASE
# ==========================================================

def create_database():

    connection = get_db_connection()


    # ------------------------------------------------------
    # USERS TABLE
    # ------------------------------------------------------

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            selected_avatar TEXT,
            current_country TEXT,
            current_language TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # CREATE ADMIN ACCOUNT
    admin_email = "sahana@gmail.com"
    admin_password = "Admin@123"

    connection.execute("""
        ALTER TABLE users
        ADD COLUMN role TEXT NOT NULL DEFAULT 'learner'
    """) if "role" not in [
        column["name"]
        for column in connection.execute(
            "PRAGMA table_info(users)"
        ).fetchall()
    ] else None

    existing_admin = connection.execute(
        "SELECT user_id FROM users WHERE email = ?",
        (admin_email,)
    ).fetchone()

    if existing_admin:
        connection.execute("""
            UPDATE users
            SET role = 'admin', password = ?
            WHERE email = ?
        """, (
            generate_password_hash(admin_password),
            admin_email
        ))
    else:
        connection.execute("""
            INSERT INTO users
                (name, email, password, role)
            VALUES (?, ?, ?, 'admin')
        """, (
            "Sahana",
            admin_email,
            generate_password_hash(admin_password)
        ))
            # CREATE OR UPDATE ADMIN ACCOUNT
    columns = connection.execute(
        "PRAGMA table_info(users)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    if "role" not in column_names:
        connection.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'learner'
        """)

    admin_email = "sahana@gmail.com"
    admin_password = "Admin@123"

    existing_admin = connection.execute(
        "SELECT user_id FROM users WHERE email = ?",
        (admin_email,)
    ).fetchone()

    if existing_admin:
        connection.execute("""
            UPDATE users
            SET role = 'admin',
                password = ?,
                onboarding_step = 'complete'
            WHERE email = ?
        """, (
            generate_password_hash(admin_password),
            admin_email
        ))
    else:
        connection.execute("""
            INSERT INTO users
                (name, email, password, role, onboarding_step)
            VALUES (?, ?, ?, 'admin', 'complete')
        """, (
            "Sahana",
            admin_email,
            generate_password_hash(admin_password)
        ))
    connection.commit()


    # ------------------------------------------------------
    # CHECK EXISTING COLUMNS
    # ------------------------------------------------------

    columns = connection.execute(
        "PRAGMA table_info(users)"
    ).fetchall()

    column_names = [
        column["name"]
        for column in columns
    ]


    # ------------------------------------------------------
    # PASSPORT ID
    # ------------------------------------------------------

    if "passport_id" not in column_names:

        connection.execute("""
            ALTER TABLE users
            ADD COLUMN passport_id TEXT
        """)


    # ------------------------------------------------------
    # ONBOARDING STEP
    # ------------------------------------------------------

    if "onboarding_step" not in column_names:

        connection.execute("""
            ALTER TABLE users
            ADD COLUMN onboarding_step TEXT DEFAULT 'avatar'
        """)
    # ------------------------------------------------------
    # USER ROLE
    # ------------------------------------------------------

    if "role" not in column_names:
        connection.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'learner'
        """)

    # ------------------------------------------------------
    # LEARNER PROGRESS
    # -----------------------------------------------------

    connection.execute("""
        CREATE TABLE IF NOT EXISTS learner_progress (
            progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            level_number INTEGER NOT NULL,
            completed INTEGER DEFAULT 0,
            score INTEGER DEFAULT 0,
            completed_at TIMESTAMP,
            UNIQUE(user_id, level_number),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)


    # ==========================================================
    # MISTAKE WORDS TABLE
    # ==========================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS mistake_words (
            mistake_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            japanese_word TEXT NOT NULL,
            english_meaning TEXT NOT NULL,
            source TEXT,
            reviewed INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)


    # ==========================================================
    # LANGUAGE CHECKPOINT TABLE
    # ==========================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS language_checkpoint (
            checkpoint_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            score INTEGER DEFAULT 0,
            passed INTEGER DEFAULT 0,
            completed_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)


    connection.commit()
    connection.close()


# ==========================================================
# GENERATE PASSPORT ID
# ==========================================================

def generate_passport_id():

    while True:

        passport_id = (
            "LQ-" +
            secrets.token_hex(3).upper()
        )

        connection = get_db_connection()

        existing = connection.execute(
            """
            SELECT user_id
            FROM users
            WHERE passport_id = ?
            """,
            (passport_id,)
        ).fetchone()

        connection.close()

        if not existing:

            return passport_id


# ==========================================================
# HOME
# ==========================================================

@app.route("/")
def home():

    if "user_id" in session:

        return redirect(
            url_for("continue_journey")
        )

    return redirect(
        url_for("login")
    )


# ==========================================================
# CONTINUE USER FLOW
# ==========================================================

@app.route("/continue")
def continue_journey():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE user_id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    connection.close()


    if not user:

        session.clear()

        return redirect(
            url_for("login")
        )


    onboarding_step = user["onboarding_step"]


    # ------------------------------------------------------
    # NEW USER -> SELECT AVATAR
    # ------------------------------------------------------

    if onboarding_step == "avatar":

        return redirect(
            url_for("avatar")
        )


    # ------------------------------------------------------
    # AVATAR SELECTED -> INTRO PAGE
    # ------------------------------------------------------

    if onboarding_step == "story":

        return redirect(
            url_for("journey_intro")
        )


    # ------------------------------------------------------
    # SELECT DESTINATION
    # ------------------------------------------------------

    if onboarding_step == "destination":

        return redirect(
            url_for("destination")
        )


    # ------------------------------------------------------
    # JAPAN SELECTED
    # ------------------------------------------------------

    if onboarding_step == "japan":

        return redirect(
            url_for("japan_intro")
        )


    # ------------------------------------------------------
    # JAPANESE COURSE STARTED
    # ------------------------------------------------------

    if onboarding_step == "learning":

        return redirect(
            url_for("japan_roadmap")
        )


    return redirect(
        url_for("dashboard")
    )


# ==========================================================
# SIGNUP
# ==========================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    message = ""


    if request.method == "POST":

        name = request.form["name"].strip()

        email = (
            request.form["email"]
            .strip()
            .lower()
        )

        password = request.form["password"]

        confirm_password = request.form[
            "confirm_password"
        ]


        # --------------------------------------------------
        # NAME VALIDATION
        # --------------------------------------------------

        if len(name) < 2 or len(name) > 30:

            message = (
                "Explorer name must contain "
                "between 2 and 30 characters."
            )

            return render_template(
                "signup.html",
                message=message
            )


        valid_name = all(
            character.isalpha()
            or character in " -'"
            for character in name
        )


        if not valid_name:

            message = (
                "Explorer name can contain only "
                "letters, spaces, hyphens and apostrophes."
            )

            return render_template(
                "signup.html",
                message=message
            )


        # --------------------------------------------------
        # EMAIL VALIDATION
        # --------------------------------------------------

        email_pattern = (
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        )


        if not re.match(
            email_pattern,
            email
        ):

            message = (
                "Please enter a valid email address."
            )

            return render_template(
                "signup.html",
                message=message
            )


        # --------------------------------------------------
        # PASSWORDS MATCH
        # --------------------------------------------------

        if password != confirm_password:

            message = (
                "Passwords do not match."
            )

            return render_template(
                "signup.html",
                message=message
            )


        # --------------------------------------------------
        # PASSWORD SECURITY
        # --------------------------------------------------

        if len(password) < 8:

            message = (
                "Password must contain "
                "at least 8 characters."
            )

            return render_template(
                "signup.html",
                message=message
            )


        if not re.search(
            r"[A-Z]",
            password
        ):

            message = (
                "Password must contain "
                "at least one uppercase letter."
            )

            return render_template(
                "signup.html",
                message=message
            )


        if not re.search(
            r"[a-z]",
            password
        ):

            message = (
                "Password must contain "
                "at least one lowercase letter."
            )

            return render_template(
                "signup.html",
                message=message
            )


        if not re.search(
            r"[0-9]",
            password
        ):

            message = (
                "Password must contain "
                "at least one number."
            )

            return render_template(
                "signup.html",
                message=message
            )


        if not re.search(
            r"[!@#$%^&*]",
            password
        ):

            message = (
                "Password must contain at least "
                "one special character "
                "(! @ # $ % ^ & *)."
            )

            return render_template(
                "signup.html",
                message=message
            )


        # --------------------------------------------------
        # CHECK EXISTING ACCOUNT
        # --------------------------------------------------

        connection = get_db_connection()

        existing_user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()


        if existing_user:

            connection.close()

            message = (
                "An account with this email "
                "already exists."
            )

            return render_template(
                "signup.html",
                message=message
            )


        # --------------------------------------------------
        # CREATE ACCOUNT
        # --------------------------------------------------

        hashed_password = (
            generate_password_hash(
                password
            )
        )

        passport_id = (
            generate_passport_id()
        )


        cursor = connection.execute(
            """
            INSERT INTO users
            (
                name,
                email,
                password,
                passport_id,
                onboarding_step
            )

            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                hashed_password,
                passport_id,
                "avatar"
            )
        )


        connection.commit()

        user_id = cursor.lastrowid

        connection.close()


        # --------------------------------------------------
        # CREATE SESSION
        # --------------------------------------------------

        session["user_id"] = user_id
        session["name"] = name
        session["passport_id"] = passport_id
        session["selected_avatar"] = None
        session["current_country"] = None
        session["current_language"] = None


        return redirect(
            url_for("avatar")
        )


    return render_template(
        "signup.html",
        message=message
    )


# ==========================================================
# LOGIN
# ==========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    message = ""


    if request.method == "POST":

        email = (
            request.form["email"]
            .strip()
            .lower()
        )

        password = request.form["password"]


        connection = get_db_connection()


        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()


        if user and check_password_hash(
            user["password"],
            password
        ):

            passport_id = user["passport_id"]


            # ----------------------------------------------
            # OLD ACCOUNT WITHOUT PASSPORT
            # ----------------------------------------------

            if not passport_id:

                passport_id = (
                    generate_passport_id()
                )

                connection.execute(
                    """
                    UPDATE users
                    SET passport_id = ?
                    WHERE user_id = ?
                    """,
                    (
                        passport_id,
                        user["user_id"]
                    )
                )

                connection.commit()


            # ----------------------------------------------
            # CREATE LOGIN SESSION
            # ----------------------------------------------

            session["user_id"] = (
                user["user_id"]
            )

            session["name"] = (
                user["name"]
            )

            session["passport_id"] = (
                passport_id
            )

            session["selected_avatar"] = (
                user["selected_avatar"]
            )

            session["current_country"] = (
                user["current_country"]
            )

            session["current_language"] = (
                user["current_language"]
            )


            connection.close()


            return redirect(
                url_for("continue_journey")
            )


        connection.close()

        message = (
            "Incorrect email or password."
        )


    return render_template(
        "login.html",
        message=message
    )


# ==========================================================
# AVATAR SELECTION
# ==========================================================

@app.route(
    "/avatar",
    methods=["GET", "POST"]
)
def avatar():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )


    message = ""


    if request.method == "POST":

        selected_avatar = (
            request.form.get(
                "selected_avatar"
            )
        )


        allowed_avatars = [
            "nova",
            "atlas"
        ]


        if selected_avatar not in allowed_avatars:

            message = (
                "Please choose an explorer."
            )

            return render_template(
                "avatar.html",
                name=session.get("name"),
                passport_id=session.get(
                    "passport_id"
                ),
                message=message
            )


        connection = get_db_connection()


        connection.execute(
            """
            UPDATE users

            SET
                selected_avatar = ?,
                onboarding_step = ?

            WHERE user_id = ?
            """,
            (
                selected_avatar,
                "story",
                session["user_id"]
            )
        )


        connection.commit()
        connection.close()


        session["selected_avatar"] = (
            selected_avatar
        )


        return redirect(
            url_for("journey_intro")
        )


    return render_template(
        "avatar.html",

        name=session.get(
            "name"
        ),

        passport_id=session.get(
            "passport_id"
        ),

        message=message
    )


# ==========================================================
# INTRO PAGE
# ==========================================================

@app.route("/journey")
def journey_intro():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )


    return render_template(
        "journey_intro_placeholder.html",

        name=session.get(
            "name"
        ),

        avatar=session.get(
            "selected_avatar"
        ),

        passport_id=session.get(
            "passport_id"
        )
    )


# ==========================================================
# DESTINATION SELECTION
# ==========================================================

@app.route("/destination")
def destination():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    connection.execute(
        """
        UPDATE users
        SET onboarding_step = ?
        WHERE user_id = ?
        """,
        (
            "destination",
            session["user_id"]
        )
    )


    connection.commit()
    connection.close()


    return render_template(
        "destination.html",

        name=session.get(
            "name"
        ),

        passport_id=session.get(
            "passport_id"
        ),

        avatar=session.get(
            "selected_avatar"
        )
    )


# ==========================================================
# JAPAN / ENTRY VISA
# ==========================================================

@app.route("/japan")
def japan_intro():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    connection.execute(
        """
        UPDATE users

        SET
            current_country = ?,
            current_language = ?,
            onboarding_step = ?

        WHERE user_id = ?
        """,
        (
            "Japan",
            "Japanese",
            "japan",
            session["user_id"]
        )
    )


    connection.commit()
    connection.close()


    session["current_country"] = "Japan"
    session["current_language"] = "Japanese"


    return render_template(
        "japan_intro.html",

        name=session.get(
            "name"
        ),

        avatar=session.get(
            "selected_avatar"
        ),

        passport_id=session.get(
            "passport_id"
        ),

        country="Japan",
        language="Japanese"
    )


# ==========================================================
# JAPANESE COURSE ROADMAP
# ==========================================================

@app.route("/japan/roadmap")
def japan_roadmap():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()

    connection.execute(
        """
        UPDATE users
        SET onboarding_step = ?
        WHERE user_id = ?
        """,
        (
            "learning",
            session["user_id"]
        )
    )

    progress_rows = connection.execute(
        """
        SELECT level_number, completed
        FROM learner_progress
        WHERE user_id = ?
        """,
        (session["user_id"],)
    ).fetchall()

    connection.commit()
    connection.close()

    completed_levels = {
        row["level_number"]
        for row in progress_rows
        if row["completed"] == 1
    }

    level1_completed = 1 in completed_levels
    level2_completed = 2 in completed_levels
    level3_completed = 3 in completed_levels
    level4_completed = 4 in completed_levels

    level2_unlocked = level1_completed
    level3_unlocked = level2_completed
    level4_unlocked = level3_completed

    final_unlocked = level4_completed

    return render_template(
        "roadmap.html",

        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id"),

        level1_completed=level1_completed,

        level2_unlocked=level2_unlocked,
        level2_completed=level2_completed,

        level3_unlocked=level3_unlocked,
        level3_completed=level3_completed,

        level4_unlocked=level4_unlocked,
        level4_completed=level4_completed,

        final_unlocked=final_unlocked
    )


# ==========================================================
# DASHBOARD
# ==========================================================

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()


    # ------------------------------------------------------
    # GET USER
    # ------------------------------------------------------

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE user_id = ?
        """,
        (session["user_id"],)
    ).fetchone()


    # ------------------------------------------------------
    # GET LEVEL PROGRESS
    # ------------------------------------------------------

    progress_rows = connection.execute(
        """
        SELECT level_number, completed, score
        FROM learner_progress
        WHERE user_id = ?
        ORDER BY level_number
        """,
        (session["user_id"],)
    ).fetchall()


    progress = {}

    for row in progress_rows:

        progress[row["level_number"]] = {
            "completed": row["completed"],
            "score": row["score"]
        }


    # ------------------------------------------------------
    # COMPLETED LEVEL COUNT
    # ------------------------------------------------------

    completed_levels = sum(
        1
        for row in progress_rows
        if row["completed"] == 1
        and row["level_number"] in [1, 2, 3, 4]
    )


    # ------------------------------------------------------
    # PERMANENT FINAL CHECKPOINT STATUS
    # ------------------------------------------------------

    checkpoint = connection.execute(
        """
        SELECT passed
        FROM language_checkpoint
        WHERE user_id = ?
        ORDER BY checkpoint_id DESC
        LIMIT 1
        """,
        (session["user_id"],)
    ).fetchone()


    japan_completed = (
        checkpoint is not None
        and checkpoint["passed"] == 1
    )


    # ------------------------------------------------------
    # MISTAKE WORD COUNTS
    # ------------------------------------------------------

    mistake_count = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM mistake_words
        WHERE user_id = ?
        AND reviewed = 0
        """,
        (session["user_id"],)
    ).fetchone()["total"]


    reviewed_count = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM mistake_words
        WHERE user_id = ?
        AND reviewed = 1
        """,
        (session["user_id"],)
    ).fetchone()["total"]


    connection.close()


    return render_template(
        "dashboard.html",

        name=user["name"],
        avatar=user["selected_avatar"],
        passport_id=session.get("passport_id"),

        current_country=user["current_country"],
        current_language=user["current_language"],

        progress=progress,

        completed_levels=completed_levels,

        japan_completed=japan_completed,

        mistake_count=mistake_count,

        reviewed_count=reviewed_count
    )


# ==========================================================
# REVIEW MISTAKE WORDS
# ==========================================================

@app.route("/review-words")
def review_words():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()


    mistakes = connection.execute(
        """
        SELECT *
        FROM mistake_words
        WHERE user_id = ?
        AND reviewed = 0
        ORDER BY created_at DESC
        """,
        (session["user_id"],)
    ).fetchall()


    reviewed_words = connection.execute(
        """
        SELECT *
        FROM mistake_words
        WHERE user_id = ?
        AND reviewed = 1
        ORDER BY created_at DESC
        """,
        (session["user_id"],)
    ).fetchall()


    connection.close()


    return render_template(
        "review_words.html",
        mistakes=mistakes,
        reviewed_words=reviewed_words
    )


# ==========================================================
# MARK MISTAKE AS REVIEWED
# ==========================================================

@app.route(
    "/review-words/<int:mistake_id>/complete",
    methods=["POST"]
)
def complete_review_word(mistake_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()


    connection.execute(
        """
        UPDATE mistake_words
        SET reviewed = 1
        WHERE mistake_id = ?
        AND user_id = ?
        """,
        (
            mistake_id,
            session["user_id"]
        )
    )


    connection.commit()
    connection.close()


    return redirect(
        url_for("review_words")
    )


# ==========================================================
# FORGOT WORDS DASHBOARD
# ==========================================================

@app.route("/forgot-words")
def forgot_words():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    forgotten_words = connection.execute(
        """
        SELECT *
        FROM mistake_words
        WHERE user_id = ?
        AND reviewed = 0
        ORDER BY created_at DESC
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    return render_template(
        "forgot_words.html",
        forgotten_words=forgotten_words
    )


# ==========================================================
# MARK FORGOT WORD AS REMEMBERED
# ==========================================================

@app.route(
    "/forgot-words/<int:word_id>/remember",
    methods=["POST"]
)
def forgot_word_remembered(word_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    connection.execute(
        """
        UPDATE mistake_words
        SET reviewed = 1
        WHERE mistake_id = ?
        AND user_id = ?
        """,
        (
            word_id,
            session["user_id"]
        )
    )

    connection.commit()
    connection.close()

    return redirect(
        url_for("forgot_words")
    )


# ==========================================================
# SAVE MISTAKE WORD
# ==========================================================

@app.route("/save-mistake", methods=["POST"])
def save_mistake():

    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401

    data = request.get_json(silent=True) or {}

    japanese_word = data.get("japanese_word")
    english_meaning = data.get("english_meaning")
    source = data.get("source", "Japan Journey")


    if not japanese_word or not english_meaning:

        return jsonify({
            "success": False
        }), 400


    connection = get_db_connection()


    existing = connection.execute(
        """
        SELECT mistake_id
        FROM mistake_words
        WHERE user_id = ?
        AND japanese_word = ?
        AND source = ?
        """,
        (
            session["user_id"],
            japanese_word,
            source
        )
    ).fetchone()


    if existing is None:

        connection.execute(
            """
            INSERT INTO mistake_words (
                user_id,
                japanese_word,
                english_meaning,
                source,
                reviewed
            )
            VALUES (?, ?, ?, ?, 0)
            """,
            (
                session["user_id"],
                japanese_word,
                english_meaning,
                source
            )
        )

    else:

        connection.execute(
            """
            UPDATE mistake_words
            SET reviewed = 0
            WHERE mistake_id = ?
            """,
            (
                existing["mistake_id"],
            )
        )


    connection.commit()
    connection.close()


    return jsonify({
        "success": True
    })


# ==========================================================
# LOGOUT
# ==========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# ==========================================================
# LEVEL 1 - FIRST WORDS
# ==========================================================

@app.route("/japan/level/1")
def level1():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    return render_template(
        "level1.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 1 - GUIDED PRACTICE
# ==========================================================

@app.route("/japan/level/1/practice")
def level1_practice():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    return render_template(
        "level1_practice.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 1 - MCQ CHALLENGE
# ==========================================================

@app.route("/japan/level/1/challenge")
def level1_challenge():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    return render_template(
        "level1_challenge.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# SAVE LEVEL 1 RESULT
# ==========================================================

@app.route("/japan/level/1/complete", methods=["POST"])
def complete_level1():

    if "user_id" not in session:
        return {"success": False}, 401

    data = request.get_json(silent=True) or {}

    score = int(data.get("score", 0))


    # Level 1 requires at least 4/6

    if score < 4:

        return {
            "success": False,
            "message": "Challenge not passed"
        }


    connection = get_db_connection()


    connection.execute("""
        INSERT INTO learner_progress
            (user_id, level_number, completed, score, completed_at)

        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)

        ON CONFLICT(user_id, level_number)
        DO UPDATE SET
            completed = 1,
            score = CASE
                WHEN excluded.score > score
                THEN excluded.score
                ELSE score
            END,
            completed_at = CURRENT_TIMESTAMP
    """, (
        session["user_id"],
        1,
        1,
        score
    ))


    connection.commit()
    connection.close()


    return {
        "success": True,
        "score": score
    }


# ==========================================================
# LEVEL 2 - EVERYDAY REQUESTS
# ==========================================================

@app.route("/japan/level/2")
def level2():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()

    level1_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 1
        """,
        (session["user_id"],)
    ).fetchone()

    connection.close()


    if (
        level1_progress is None
        or level1_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level2.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 2 - GUIDED PRACTICE
# ==========================================================

@app.route("/japan/level/2/practice")
def level2_practice():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()

    level1_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 1
        """,
        (session["user_id"],)
    ).fetchone()

    connection.close()


    if (
        level1_progress is None
        or level1_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level2_practice.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 2 - CHALLENGE
# ==========================================================

@app.route("/japan/level/2/challenge")
def level2_challenge():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()

    level1_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 1
        """,
        (session["user_id"],)
    ).fetchone()

    connection.close()


    if (
        level1_progress is None
        or level1_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level2_challenge.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# COMPLETE LEVEL 2 - SAVE PROGRESS
# ==========================================================

@app.route("/japan/level/2/complete", methods=["POST"])
def complete_level2():

    if "user_id" not in session:
        return {
            "success": False,
            "message": "Not logged in"
        }, 401


    data = request.get_json(silent=True) or {}

    score = data.get("score", 0)


    connection = get_db_connection()


    existing = connection.execute(
        """
        SELECT progress_id
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 2
        """,
        (session["user_id"],)
    ).fetchone()


    if existing:

        connection.execute(
            """
            UPDATE learner_progress
            SET completed = 1,
                score = ?,
                completed_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
            AND level_number = 2
            """,
            (
                score,
                session["user_id"]
            )
        )

    else:

        connection.execute(
            """
            INSERT INTO learner_progress
            (
                user_id,
                level_number,
                completed,
                score,
                completed_at
            )
            VALUES (?, 2, 1, ?, CURRENT_TIMESTAMP)
            """,
            (
                session["user_id"],
                score
            )
        )


    connection.commit()
    connection.close()


    return {
        "success": True,
        "level": 2,
        "completed": True,
        "score": score
    }


# ==========================================================
# LEVEL 3 - SHOPPING & NUMBERS
# ==========================================================

@app.route("/japan/level/3")
def level3():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()


    level2_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 2
        """,
        (session["user_id"],)
    ).fetchone()


    connection.close()


    if (
        level2_progress is None
        or level2_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level3.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 3 - GUIDED PRACTICE
# ==========================================================

@app.route("/japan/level/3/practice")
def level3_practice():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()


    level2_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 2
        """,
        (session["user_id"],)
    ).fetchone()


    connection.close()


    if (
        level2_progress is None
        or level2_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level3_practice.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 3 - CHALLENGE
# ==========================================================

@app.route("/japan/level/3/challenge")
def level3_challenge():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()


    level2_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 2
        """,
        (session["user_id"],)
    ).fetchone()


    connection.close()


    if (
        level2_progress is None
        or level2_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level3_challenge.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# COMPLETE LEVEL 3 - SAVE PROGRESS
# ==========================================================

@app.route("/japan/level/3/complete", methods=["POST"])
def complete_level3():

    if "user_id" not in session:
        return {
            "success": False,
            "message": "Not logged in"
        }, 401


    data = request.get_json(silent=True) or {}

    score = data.get("score", 0)


    connection = get_db_connection()


    existing = connection.execute(
        """
        SELECT progress_id
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 3
        """,
        (session["user_id"],)
    ).fetchone()


    if existing:

        connection.execute(
            """
            UPDATE learner_progress
            SET completed = 1,
                score = ?,
                completed_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
            AND level_number = 3
            """,
            (
                score,
                session["user_id"]
            )
        )

    else:

        connection.execute(
            """
            INSERT INTO learner_progress
            (
                user_id,
                level_number,
                completed,
                score,
                completed_at
            )
            VALUES (?, 3, 1, ?, CURRENT_TIMESTAMP)
            """,
            (
                session["user_id"],
                score
            )
        )


    connection.commit()
    connection.close()


    return {
        "success": True,
        "level": 3,
        "completed": True,
        "score": score
    }


# ==========================================================
# LEVEL 4 - GETTING AROUND
# ==========================================================

@app.route("/japan/level/4")
def level4():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()


    level3_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 3
        """,
        (session["user_id"],)
    ).fetchone()


    connection.close()


    if (
        level3_progress is None
        or level3_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level4.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 4 - GUIDED PRACTICE
# ==========================================================

@app.route("/japan/level/4/practice")
def level4_practice():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()


    level3_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 3
        """,
        (session["user_id"],)
    ).fetchone()


    connection.close()


    if (
        level3_progress is None
        or level3_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level4_practice.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# LEVEL 4 - CHALLENGE
# ==========================================================

@app.route("/japan/level/4/challenge")
def level4_challenge():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))

    connection = get_db_connection()


    level3_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 3
        """,
        (session["user_id"],)
    ).fetchone()


    connection.close()


    if (
        level3_progress is None
        or level3_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "level4_challenge.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# COMPLETE LEVEL 4 - SAVE PROGRESS
# ==========================================================

@app.route("/japan/level/4/complete", methods=["POST"])
def complete_level4():

    if "user_id" not in session:
        return {
            "success": False,
            "message": "Not logged in"
        }, 401


    data = request.get_json(silent=True) or {}

    score = data.get("score", 0)


    connection = get_db_connection()


    existing = connection.execute(
        """
        SELECT progress_id
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 4
        """,
        (session["user_id"],)
    ).fetchone()


    if existing:

        connection.execute(
            """
            UPDATE learner_progress

            SET completed = 1,
                score = ?,
                completed_at = CURRENT_TIMESTAMP

            WHERE user_id = ?
            AND level_number = 4
            """,
            (
                score,
                session["user_id"]
            )
        )

    else:

        connection.execute(
            """
            INSERT INTO learner_progress
            (
                user_id,
                level_number,
                completed,
                score,
                completed_at
            )

            VALUES (?, 4, 1, ?, CURRENT_TIMESTAMP)
            """,
            (
                session["user_id"],
                score
            )
        )


    connection.commit()
    connection.close()


    return {
        "success": True,
        "level": 4,
        "completed": True,
        "score": score
    }


# ==========================================================
# FINAL LANGUAGE CHECKPOINT
# ==========================================================

@app.route("/japan/final")
def japan_final():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("current_country") != "Japan":
        return redirect(url_for("destination"))


    connection = get_db_connection()


    level4_progress = connection.execute(
        """
        SELECT completed
        FROM learner_progress
        WHERE user_id = ?
        AND level_number = 4
        """,
        (session["user_id"],)
    ).fetchone()


    connection.close()


    if (
        level4_progress is None
        or level4_progress["completed"] != 1
    ):

        return redirect(
            url_for("japan_roadmap")
        )


    return render_template(
        "final_checkpoint.html",
        name=session.get("name"),
        avatar=session.get("selected_avatar"),
        passport_id=session.get("passport_id")
    )


# ==========================================================
# SAVE FINAL LANGUAGE CHECKPOINT
# ==========================================================

@app.route(
    "/japan/final/complete",
    methods=["POST"]
)
def complete_final_checkpoint():

    if "user_id" not in session:

        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401


    data = request.get_json(
        silent=True
    ) or {}


    try:

        score = int(
            data.get(
                "score",
                0
            )
        )

    except (
        TypeError,
        ValueError
    ):

        score = 0


    # ------------------------------------------------------
    # FINAL CHECKPOINT
    # 4 QUESTIONS
    # 3/4 = PASS
    # ------------------------------------------------------

    score = max(
        0,
        min(
            score,
            4
        )
    )


    passed = 1 if score >= 3 else 0


    connection = get_db_connection()


    existing = connection.execute(
        """
        SELECT checkpoint_id
        FROM language_checkpoint
        WHERE user_id = ?
        ORDER BY checkpoint_id DESC
        LIMIT 1
        """,
        (
            session["user_id"],
        )
    ).fetchone()


    if existing:

        connection.execute(
            """
            UPDATE language_checkpoint

            SET
                score = ?,
                passed = ?,
                completed_at = CURRENT_TIMESTAMP

            WHERE checkpoint_id = ?
            """,
            (
                score,
                passed,
                existing["checkpoint_id"]
            )
        )

    else:

        connection.execute(
            """
            INSERT INTO language_checkpoint
            (
                user_id,
                score,
                passed,
                completed_at
            )

            VALUES (
                ?,
                ?,
                ?,
                CURRENT_TIMESTAMP
            )
            """,
            (
                session["user_id"],
                score,
                passed
            )
        )


    connection.commit()
    connection.close()


    return jsonify({
        "success": True,
        "score": score,
        "passed": passed == 1
    })


# ==========================================================
# GET FINAL CHECKPOINT STATUS
# ==========================================================

@app.route(
    "/japan/final/status"
)
def final_checkpoint_status():

    if "user_id" not in session:

        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401


    connection = get_db_connection()


    checkpoint = connection.execute(
        """
        SELECT
            score,
            passed,
            completed_at
        FROM language_checkpoint
        WHERE user_id = ?
        ORDER BY checkpoint_id DESC
        LIMIT 1
        """,
        (
            session["user_id"],
        )
    ).fetchone()


    connection.close()


    if checkpoint is None:

        return jsonify({
            "success": True,
            "completed": False,
            "score": 0,
            "passed": False
        })


    return jsonify({
        "success": True,
        "completed": True,
        "score": checkpoint["score"],
        "passed": checkpoint["passed"] == 1,
        "completed_at": checkpoint["completed_at"]
    })

# ==========================================================
# ADMINISTRATOR LOGIN
# ==========================================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    message = ""

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            AND role = 'admin'
            """,
            (email,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["role"] = "admin"

            return redirect(url_for("admin_dashboard"))

        message = "Invalid administrator email or password."

    return render_template("admin_login.html", message=message)


# ==========================================================
# ADMINISTRATOR ACCESS CHECK
# ==========================================================

def admin_access_allowed():

    return (
        "user_id" in session
        and session.get("role") == "admin"
    )


# ==========================================================
# ADMINISTRATOR DASHBOARD
# ==========================================================

@app.route("/admin")
def admin_dashboard():

    if not admin_access_allowed():
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    learner_count = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'learner'
        """
    ).fetchone()["total"]

    completed_level_count = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM learner_progress
        WHERE completed = 1
        """
    ).fetchone()["total"]

    checkpoint_count = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM language_checkpoint
        """
    ).fetchone()["total"]

    passed_checkpoint_count = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM language_checkpoint
        WHERE passed = 1
        """
    ).fetchone()["total"]

    connection.close()

    return render_template(
        "admin_panel.html",
        section="dashboard",
        title="Administrator Dashboard",
        learner_count=learner_count,
        completed_level_count=completed_level_count,
        checkpoint_count=checkpoint_count,
        passed_checkpoint_count=passed_checkpoint_count
    )


# ==========================================================
# MANAGE LEARNERS
# ==========================================================

@app.route("/admin/learners")
def admin_learners():

    if not admin_access_allowed():
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    learners = connection.execute(
        """
        SELECT user_id, name, email, passport_id, created_at
        FROM users
        WHERE role = 'learner'
        ORDER BY user_id DESC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "admin_panel.html",
        section="learners",
        title="Manage Learners",
        learners=learners
    )


# ==========================================================
# MANAGE LEARNING CONTENT
# ==========================================================

@app.route("/admin/content")
def admin_content():

    if not admin_access_allowed():
        return redirect(url_for("admin_login"))

    # This displays the current course structure.
    # Your existing lessons remain in their current HTML files.

    content_items = [
        ("Level 1", "First Words", "Greetings and polite basics"),
        ("Level 2", "Everyday Requests", "Food, water and polite requests"),
        ("Level 3", "Shopping & Numbers", "Numbers, prices and shopping"),
        ("Level 4", "Getting Around", "Directions, stations and transport")
    ]

    return render_template(
        "admin_panel.html",
        section="content",
        title="Manage Learning Content",
        content_items=content_items
    )


# ==========================================================
# MANAGE LEVELS AND CHALLENGES
# ==========================================================

@app.route("/admin/levels")
def admin_levels():

    if not admin_access_allowed():
        return redirect(url_for("admin_login"))

    levels = [
        (1, "First Words", "Greetings and polite basics"),
        (2, "Everyday Requests", "Simple everyday requests"),
        (3, "Shopping & Numbers", "Numbers, prices and buying"),
        (4, "Getting Around", "Directions and transportation")
    ]

    return render_template(
        "admin_panel.html",
        section="levels",
        title="Manage Levels & Challenges",
        levels=levels
    )


# ==========================================================
# MANAGE FINAL CHECKPOINT
# ==========================================================

@app.route("/admin/checkpoint")
def admin_checkpoint():

    if not admin_access_allowed():
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    checkpoint_results = connection.execute(
        """
        SELECT
            language_checkpoint.checkpoint_id,
            users.name,
            users.email,
            language_checkpoint.score,
            language_checkpoint.passed,
            language_checkpoint.completed_at
        FROM language_checkpoint
        JOIN users
            ON users.user_id = language_checkpoint.user_id
        ORDER BY language_checkpoint.completed_at DESC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "admin_panel.html",
        section="checkpoint",
        title="Manage Final Checkpoint",
        checkpoint_results=checkpoint_results
    )


# ==========================================================
# VIEW LEARNER PROGRESS
# ==========================================================

@app.route("/admin/progress")
def admin_progress():

    if not admin_access_allowed():
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    progress_rows = connection.execute(
        """
        SELECT
            u.user_id,
            u.name,
            u.email,

            (
                SELECT COUNT(*)
                FROM learner_progress lp
                WHERE lp.user_id = u.user_id
                AND lp.completed = 1
                AND lp.level_number BETWEEN 1 AND 4
            ) AS completed_levels,

            (
                SELECT lc.score
                FROM language_checkpoint lc
                WHERE lc.user_id = u.user_id
                ORDER BY lc.checkpoint_id DESC
                LIMIT 1
            ) AS checkpoint_score,

            (
                SELECT lc.passed
                FROM language_checkpoint lc
                WHERE lc.user_id = u.user_id
                ORDER BY lc.checkpoint_id DESC
                LIMIT 1
            ) AS checkpoint_passed

        FROM users u
        WHERE u.role = 'learner'
        ORDER BY u.name
        """
    ).fetchall()

    connection.close()

    return render_template(
        "admin_panel.html",
        section="progress",
        title="Learner Progress",
        progress_rows=progress_rows
    )


# ==========================================================
# ADMINISTRATOR LOGOUT
# ==========================================================

@app.route("/admin/logout")
def admin_logout():

    session.clear()

    return redirect(url_for("admin_login"))
# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":

    create_database()


    print("\n----------------------------------")
    print("LINGUAQUEST SERVER STARTED")
    print("----------------------------------")
    print("Home:    http://127.0.0.1:5000/")
    print("Japan:   http://127.0.0.1:5000/japan")
    print("Level 1: http://127.0.0.1:5000/japan/level/1")
    print("Level 2: http://127.0.0.1:5000/japan/level/2")
    print("----------------------------------\n")


    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )