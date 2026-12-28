from flask import Blueprint, request
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import get_db_connection
from utils.response import success_response, error_response


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth"
)


# REGISTER
@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    if not data:
        return error_response(
            "JSON data is required"
        )

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return error_response(
            "Name, email and password are required"
        )

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT id FROM users WHERE email = %s",
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:

        cursor.close()
        connection.close()

        return error_response(
            "Email already registered",
            409
        )

    hashed_password = generate_password_hash(password)

    cursor.execute(
        """
        INSERT INTO users
        (name, email, password)
        VALUES (%s, %s, %s)
        """,
        (
            name,
            email,
            hashed_password
        )
    )

    connection.commit()

    user_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Registration successful",
        {
            "user_id": user_id,
            "name": name,
            "email": email
        },
        201
    )


# LOGIN
@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    if not data:
        return error_response(
            "JSON data is required"
        )

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return error_response(
            "Email and password are required"
        )

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT id, name, email, password, role
        FROM users
        WHERE email = %s
        """,
        (email,)
    )

    user = cursor.fetchone()

    cursor.close()
    connection.close()

    if not user:
        return error_response(
            "Invalid email or password",
            401
        )

    if not check_password_hash(
        user["password"],
        password
    ):
        return error_response(
            "Invalid email or password",
            401
        )

    return success_response(
        "Login successful",
        {
            "user_id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    )