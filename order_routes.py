from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


order_bp = Blueprint(
    "orders",
    __name__,
    url_prefix="/api/orders"
)


# GET ALL ORDERS
@order_bp.route("/", methods=["GET"])
def get_orders():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            o.id,
            o.customer_id,
            c.name AS customer_name,
            o.order_date,
            o.status,
            o.total_amount
        FROM orders o
        JOIN customers c
            ON o.customer_id = c.id
        ORDER BY o.id DESC
    """)

    orders = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Orders fetched successfully",
        orders
    )


# GET ONE ORDER
@order_bp.route("/<int:id>", methods=["GET"])
def get_order(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            o.id,
            o.customer_id,
            c.name AS customer_name,
            o.order_date,
            o.status,
            o.total_amount
        FROM orders o
        JOIN customers c
            ON o.customer_id = c.id
        WHERE o.id=%s
        """,
        (id,)
    )

    order = cursor.fetchone()

    cursor.close()
    connection.close()

    if not order:
        return error_response(
            "Order not found",
            404
        )

    return success_response(
        "Order fetched successfully",
        order
    )


# CREATE ORDER
@order_bp.route("/", methods=["POST"])
def create_order():

    data = request.get_json()

    customer_id = data.get("customer_id")
    status = data.get("status", "pending")
    total_amount = data.get("total_amount", 0)

    if not customer_id:
        return error_response(
            "Customer ID is required"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO orders
        (customer_id, status, total_amount)
        VALUES (%s, %s, %s)
        """,
        (
            customer_id,
            status,
            total_amount
        )
    )

    connection.commit()

    order_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Order created successfully",
        {"id": order_id},
        201
    )


# UPDATE ORDER
@order_bp.route("/<int:id>", methods=["PUT"])
def update_order(id):

    data = request.get_json()

    status = data.get("status")
    total_amount = data.get("total_amount")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE orders
        SET status=%s,
            total_amount=%s
        WHERE id=%s
        """,
        (
            status,
            total_amount,
            id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Order not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Order updated successfully"
    )


# DELETE ORDER
@order_bp.route("/<int:id>", methods=["DELETE"])
def delete_order(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM orders WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Order not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Order deleted successfully"
    )