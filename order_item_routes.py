
from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


order_items_bp = Blueprint(
    "order_items",
    __name__,
    url_prefix="/api/order-items"
)


# GET ALL ORDER ITEMS
@order_items_bp.route("/", methods=["GET"])
def get_order_items():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            oi.id,
            oi.order_id,
            oi.product_id,
            p.name AS product_name,
            oi.quantity,
            oi.price
        FROM order_items oi
        JOIN products p
            ON oi.product_id = p.id
        ORDER BY oi.id DESC
    """)

    items = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Order items fetched successfully",
        items
    )


# GET ONE ORDER ITEM
@order_items_bp.route("/<int:id>", methods=["GET"])
def get_order_item(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            oi.id,
            oi.order_id,
            oi.product_id,
            p.name AS product_name,
            oi.quantity,
            oi.price
        FROM order_items oi
        JOIN products p
            ON oi.product_id = p.id
        WHERE oi.id = %s
    """, (id,))

    item = cursor.fetchone()

    cursor.close()
    connection.close()

    if not item:
        return error_response(
            "Order item not found",
            404
        )

    return success_response(
        "Order item fetched successfully",
        item
    )


# CREATE ORDER ITEM
@order_items_bp.route("/", methods=["POST"])
def create_order_item():

    data = request.get_json()

    if not data:
        return error_response("JSON body is required", 400)

    order_id = data.get("order_id")
    product_id = data.get("product_id")
    quantity = data.get("quantity")
    price = data.get("price")

    if not order_id:
        return error_response("Order ID is required")

    if not product_id:
        return error_response("Product ID is required")

    if quantity is None or quantity <= 0:
        return error_response("Quantity must be greater than zero")

    if price is None or price < 0:
        return error_response("Price cannot be negative")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO order_items
            (order_id, product_id, quantity, price)
        VALUES (%s, %s, %s, %s)
    """, (
        order_id,
        product_id,
        quantity,
        price
    ))

    connection.commit()

    item_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Order item created successfully",
        {"id": item_id},
        201
    )


# UPDATE ORDER ITEM
@order_items_bp.route("/<int:id>", methods=["PUT"])
def update_order_item(id):

    data = request.get_json()

    if not data:
        return error_response("JSON body is required", 400)

    order_id = data.get("order_id")
    product_id = data.get("product_id")
    quantity = data.get("quantity")
    price = data.get("price")

    if not order_id:
        return error_response("Order ID is required")

    if not product_id:
        return error_response("Product ID is required")

    if quantity is None or quantity <= 0:
        return error_response("Quantity must be greater than zero")

    if price is None or price < 0:
        return error_response("Price cannot be negative")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE order_items
        SET order_id = %s,
            product_id = %s,
            quantity = %s,
            price = %s
        WHERE id = %s
    """, (
        order_id,
        product_id,
        quantity,
        price,
        id
    ))

    connection.commit()
    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        return error_response(
            "Order item not found or no changes made",
            404
        )

    return success_response(
        "Order item updated successfully"
    )


# DELETE ORDER ITEM
@order_items_bp.route("/<int:id>", methods=["DELETE"])
def delete_order_item(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM order_items WHERE id = %s",
        (id,)
    )

    connection.commit()
    deleted_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows == 0:
        return error_response(
            "Order item not found",
            404
        )

    return success_response(
        "Order item deleted successfully"
    )