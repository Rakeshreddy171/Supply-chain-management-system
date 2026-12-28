from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


customer_bp = Blueprint(
    "customers",
    __name__,
    url_prefix="/api/customers"
)


# GET ALL
@customer_bp.route("/", methods=["GET"])
def get_customers():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM customers ORDER BY id DESC"
    )

    customers = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Customers fetched successfully",
        customers
    )


# GET ONE
@customer_bp.route("/<int:id>", methods=["GET"])
def get_customer(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM customers WHERE id=%s",
        (id,)
    )

    customer = cursor.fetchone()

    cursor.close()
    connection.close()

    if not customer:
        return error_response(
            "Customer not found",
            404
        )

    return success_response(
        "Customer fetched successfully",
        customer
    )


# CREATE
@customer_bp.route("/", methods=["POST"])
def create_customer():

    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    address = data.get("address")
    city = data.get("city")

    if not name:
        return error_response(
            "Customer name is required"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO customers
        (name, email, phone, address, city)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            name,
            email,
            phone,
            address,
            city
        )
    )

    connection.commit()

    customer_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Customer created successfully",
        {"id": customer_id},
        201
    )


# UPDATE
@customer_bp.route("/<int:id>", methods=["PUT"])
def update_customer(id):

    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    address = data.get("address")
    city = data.get("city")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE customers
        SET name=%s,
            email=%s,
            phone=%s,
            address=%s,
            city=%s
        WHERE id=%s
        """,
        (
            name,
            email,
            phone,
            address,
            city,
            id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Customer not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Customer updated successfully"
    )


# DELETE
@customer_bp.route("/<int:id>", methods=["DELETE"])
def delete_customer(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM customers WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Customer not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Customer deleted successfully"
    )