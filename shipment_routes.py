from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


shipment_bp = Blueprint(
    "shipments",
    __name__,
    url_prefix="/api/shipments"
)


# GET ALL
@shipment_bp.route("/", methods=["GET"])
def get_shipments():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            s.id,
            s.order_id,
            s.tracking_number,
            s.carrier,
            s.shipment_date,
            s.delivery_date,
            s.status
        FROM shipments s
        ORDER BY s.id DESC
    """)

    shipments = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Shipments fetched successfully",
        shipments
    )


# GET ONE
@shipment_bp.route("/<int:id>", methods=["GET"])
def get_shipment(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM shipments WHERE id=%s",
        (id,)
    )

    shipment = cursor.fetchone()

    cursor.close()
    connection.close()

    if not shipment:
        return error_response(
            "Shipment not found",
            404
        )

    return success_response(
        "Shipment fetched successfully",
        shipment
    )


# CREATE
@shipment_bp.route("/", methods=["POST"])
def create_shipment():

    data = request.get_json()

    order_id = data.get("order_id")
    tracking_number = data.get("tracking_number")
    carrier = data.get("carrier")
    shipment_date = data.get("shipment_date")
    delivery_date = data.get("delivery_date")
    status = data.get("status", "processing")

    if not order_id:
        return error_response(
            "Order ID is required"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO shipments
        (
            order_id,
            tracking_number,
            carrier,
            shipment_date,
            delivery_date,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            order_id,
            tracking_number,
            carrier,
            shipment_date,
            delivery_date,
            status
        )
    )

    connection.commit()

    shipment_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Shipment created successfully",
        {"id": shipment_id},
        201
    )


# UPDATE
@shipment_bp.route("/<int:id>", methods=["PUT"])
def update_shipment(id):

    data = request.get_json()

    tracking_number = data.get("tracking_number")
    carrier = data.get("carrier")
    shipment_date = data.get("shipment_date")
    delivery_date = data.get("delivery_date")
    status = data.get("status")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE shipments
        SET tracking_number=%s,
            carrier=%s,
            shipment_date=%s,
            delivery_date=%s,
            status=%s
        WHERE id=%s
        """,
        (
            tracking_number,
            carrier,
            shipment_date,
            delivery_date,
            status,
            id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Shipment not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Shipment updated successfully"
    )


# DELETE
@shipment_bp.route("/<int:id>", methods=["DELETE"])
def delete_shipment(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM shipments WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Shipment not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Shipment deleted successfully"
    )