from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


warehouse_bp = Blueprint(
    "warehouses",
    __name__,
    url_prefix="/api/warehouses"
)


# GET ALL
@warehouse_bp.route("/", methods=["GET"])
def get_warehouses():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM warehouses ORDER BY id DESC"
    )

    warehouses = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Warehouses fetched successfully",
        warehouses
    )


# GET ONE
@warehouse_bp.route("/<int:id>", methods=["GET"])
def get_warehouse(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM warehouses WHERE id=%s",
        (id,)
    )

    warehouse = cursor.fetchone()

    cursor.close()
    connection.close()

    if not warehouse:
        return error_response(
            "Warehouse not found",
            404
        )

    return success_response(
        "Warehouse fetched successfully",
        warehouse
    )


# CREATE
@warehouse_bp.route("/", methods=["POST"])
def create_warehouse():

    data = request.get_json()

    name = data.get("name")
    location = data.get("location")
    city = data.get("city")
    manager_name = data.get("manager_name")
    capacity = data.get("capacity")

    if not name:
        return error_response(
            "Warehouse name is required"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO warehouses
        (name, location, city, manager_name, capacity)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            name,
            location,
            city,
            manager_name,
            capacity
        )
    )

    connection.commit()

    warehouse_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Warehouse created successfully",
        {"id": warehouse_id},
        201
    )


# UPDATE
@warehouse_bp.route("/<int:id>", methods=["PUT"])
def update_warehouse(id):

    data = request.get_json()

    name = data.get("name")
    location = data.get("location")
    city = data.get("city")
    manager_name = data.get("manager_name")
    capacity = data.get("capacity")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE warehouses
        SET name=%s,
            location=%s,
            city=%s,
            manager_name=%s,
            capacity=%s
        WHERE id=%s
        """,
        (
            name,
            location,
            city,
            manager_name,
            capacity,
            id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Warehouse not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Warehouse updated successfully"
    )


# DELETE
@warehouse_bp.route("/<int:id>", methods=["DELETE"])
def delete_warehouse(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM warehouses WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Warehouse not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Warehouse deleted successfully"
    )