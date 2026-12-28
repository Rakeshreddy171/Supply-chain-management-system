from flask import Flask, jsonify
from database.db import get_db_connection
from routes.auth_routes import auth_bp
from routes.customer_routes import customer_bp
from routes.inventory_routes import inventory_bp
from routes.order_routes import order_bp
from routes.order_item_routes import order_items_bp
from routes.product_routes import product_bp
from routes.shipment_routes import shipment_bp
from routes.supplier_routes import supplier_bp
from routes.warehouse_routes import warehouse_bp

app = Flask(__name__)

for blueprint in (
    auth_bp,
    customer_bp,
    inventory_bp,
    order_bp,
    order_items_bp,
    product_bp,
    shipment_bp,
    supplier_bp,
    warehouse_bp,
):
    app.register_blueprint(blueprint)

ALLOWED_TABLES = {
    "users",
    "suppliers",
    "products",
    "orders",
    "order_items",
    "warehouses",
    "inventory",
    "shipments",
    "customers",
}

USER_PUBLIC_COLUMNS = "id, name, email, role, created_at"


# HOME
@app.route("/")
def home():
    return jsonify({
        "success": True,
        "message": "Supply Chain Management API is running",
        "endpoints": {
            "users": "/api/users",
            "suppliers": "/api/suppliers",
            "products": "/api/products",
            "orders": "/api/orders",
            "order_items": "/api/order_items",
            "warehouses": "/api/warehouses",
            "inventory": "/api/inventory",
            "shipments": "/api/shipments",
            "customers": "/api/customers",
            "auth": "/api/auth"
        }
    })


# GET ALL DATA FROM ANY TABLE
@app.route("/api/<table_name>", methods=["GET"])
def get_table_data(table_name):
    if table_name not in ALLOWED_TABLES:
        return jsonify({
            "success": False,
            "message": "Invalid table name"
        }), 404

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        columns = USER_PUBLIC_COLUMNS if table_name == "users" else "*"
        query = f"SELECT {columns} FROM `{table_name}`"

        cursor.execute(query)

        data = cursor.fetchall()

        return jsonify({
            "success": True,
            "table": table_name,
            "count": len(data),
            "data": data
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    finally:

        cursor.close()
        connection.close()


# GET SPECIFIC RECORD BY ID
@app.route("/api/<table_name>/<int:record_id>", methods=["GET"])
def get_single_record(table_name, record_id):
    if table_name not in ALLOWED_TABLES:
        return jsonify({
            "success": False,
            "message": "Invalid table name"
        }), 404

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        columns = USER_PUBLIC_COLUMNS if table_name == "users" else "*"
        query = f"SELECT {columns} FROM `{table_name}` WHERE id = %s"

        cursor.execute(query, (record_id,))

        data = cursor.fetchone()

        # Record not found
        if not data:
            return jsonify({
                "success": False,
                "message": "Record not found"
            }), 404

        return jsonify({
            "success": True,
            "table": table_name,
            "data": data
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )