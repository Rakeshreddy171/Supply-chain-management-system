from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


supplier_bp = Blueprint(
    "suppliers",
    __name__,
    url_prefix="/api/suppliers"
)


# GET ALL SUPPLIERS
@supplier_bp.route("/", methods=["GET"])
def get_suppliers():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM suppliers ORDER BY id DESC"
    )

    suppliers = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Suppliers fetched successfully",
        suppliers
    )


# GET SINGLE SUPPLIER
@supplier_bp.route("/<int:id>", methods=["GET"])
def get_supplier(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM suppliers WHERE id = %s",
        (id,)
    )

    supplier = cursor.fetchone()

    cursor.close()
    connection.close()

    if not supplier:
        return error_response(
            "Supplier not found",
            404
        )

    return success_response(
        "Supplier fetched successfully",
        supplier
    )


# CREATE SUPPLIER
@supplier_bp.route("/", methods=["POST"])
def create_supplier():

    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    address = data.get("address")
    city = data.get("city")
    status = data.get("status", "active")

    if not name:
        return error_response(
            "Supplier name is required"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO suppliers
        (name, email, phone, address, city, status)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            name,
            email,
            phone,
            address,
            city,
            status
        )
    )

    connection.commit()

    supplier_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Supplier created successfully",
        {"id": supplier_id},
        201
    )


# UPDATE SUPPLIER
@supplier_bp.route("/<int:id>", methods=["PUT"])
def update_supplier(id):

    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    address = data.get("address")
    city = data.get("city")
    status = data.get("status")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE suppliers
        SET name=%s,
            email=%s,
            phone=%s,
            address=%s,
            city=%s,
            status=%s
        WHERE id=%s
        """,
        (
            name,
            email,
            phone,
            address,
            city,
            status,
            id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Supplier not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Supplier updated successfully"
    )


# DELETE SUPPLIER
@supplier_bp.route("/<int:id>", methods=["DELETE"])
def delete_supplier(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM suppliers WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Supplier not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Supplier deleted successfully"
    )