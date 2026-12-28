from flask import Blueprint, request
from database.db import get_db_connection
from utils.response import success_response, error_response


product_bp = Blueprint(
    "products",
    __name__,
    url_prefix="/api/products"
)


# GET ALL
@product_bp.route("/", methods=["GET"])
def get_products():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            p.id,
            p.name,
            p.sku,
            p.description,
            p.price,
            p.supplier_id,
            s.name AS supplier_name
        FROM products p
        LEFT JOIN suppliers s
        ON p.supplier_id = s.id
        ORDER BY p.id DESC
    """)

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return success_response(
        "Products fetched successfully",
        products
    )


# GET ONE
@product_bp.route("/<int:id>", methods=["GET"])
def get_product(id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM products WHERE id=%s",
        (id,)
    )

    product = cursor.fetchone()

    cursor.close()
    connection.close()

    if not product:
        return error_response(
            "Product not found",
            404
        )

    return success_response(
        "Product fetched successfully",
        product
    )


# CREATE
@product_bp.route("/", methods=["POST"])
def create_product():

    data = request.get_json()

    name = data.get("name")
    sku = data.get("sku")
    description = data.get("description")
    price = data.get("price")
    supplier_id = data.get("supplier_id")

    if not name or not sku or price is None:
        return error_response(
            "Name, SKU and price are required"
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO products
        (name, sku, description, price, supplier_id)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            name,
            sku,
            description,
            price,
            supplier_id
        )
    )

    connection.commit()

    product_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return success_response(
        "Product created successfully",
        {"id": product_id},
        201
    )


# UPDATE
@product_bp.route("/<int:id>", methods=["PUT"])
def update_product(id):

    data = request.get_json()

    name = data.get("name")
    sku = data.get("sku")
    description = data.get("description")
    price = data.get("price")
    supplier_id = data.get("supplier_id")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE products
        SET name=%s,
            sku=%s,
            description=%s,
            price=%s,
            supplier_id=%s
        WHERE id=%s
        """,
        (
            name,
            sku,
            description,
            price,
            supplier_id,
            id
        )
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Product not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Product updated successfully"
    )


# DELETE
@product_bp.route("/<int:id>", methods=["DELETE"])
def delete_product(id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM products WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        cursor.close()
        connection.close()

        return error_response(
            "Product not found",
            404
        )

    cursor.close()
    connection.close()

    return success_response(
        "Product deleted successfully"
    )