from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


inventory_bp = Blueprint(
    "inventory",
    __name__,
    url_prefix="/api/inventory"
)


# GET ALL INVENTORY
@inventory_bp.route("/", methods=["GET"])
def get_inventory():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            i.id,
            i.product_id,
            p.name AS product_name,
            i.warehouse_id,
            w.name AS warehouse_name,
            i.quantity,
            i.reorder_level,
            i.updated_at
        FROM inventory i
        JOIN products p
            ON i.product_id = p.id
        JOIN warehouses w
            ON i.warehouse_id = w.id
        ORDER BY i.id DESC
    """)

    inventory = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Inventory fetched successfully",
        inventory
    )


# GET ONE
@inventory_bp.route("/<int:id>", methods=["GET"])
def get_inventory_item(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM inventory WHERE id=%s",
        (id,)
    )

    item = cursor.fetchone()

    cursor.close()
    connection.close()

    if not item:
        return error_response(
            "Inventory record not found",
            404
        )

    return success_response(
        "Inventory record fetched successfully",
        item
    )


# CREATE
@inventory_bp.route("/", methods=["POST"])
def create_inventory():

    data = request.get_json()

    product_id = data.get("product_id")
    warehouse_id = data.get("warehouse_id")
    quantity = data.get("quantity", 0)
    reorder_level = data.get("reorder_level", 10)

    if not product_id or not warehouse_id:
        return error_response(
            "Product ID and warehouse ID are required"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO inventory
        (product_id, warehouse_id, quantity, reorder_level)
        VALUES (%s, %s, %s, %s)
        """,
        (
            product_id,
            warehouse_id,
            quantity,
            reorder_level
        )
    )

    connection.commit()

    inventory_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Inventory created successfully",
        {"id": inventory_id},
        201
    )


# UPDATE
@inventory_bp.route("/<int:id>", methods=["PUT"])
def update_inventory(id):

    data = request.get_json()

    quantity = data.get("quantity")
    reorder_level = data.get("reorder_level")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE inventory
        SET quantity=%s,
            reorder_level=%s
        WHERE id=%s
        """,
        (
            quantity,
            reorder_level,
            id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Inventory record not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Inventory updated successfully"
    )


# DELETE
@inventory_bp.route("/<int:id>", methods=["DELETE"])
def delete_inventory(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM inventory WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Inventory record not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Inventory deleted successfully"
    )