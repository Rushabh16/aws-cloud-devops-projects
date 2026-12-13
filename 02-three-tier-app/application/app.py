from flask import Flask, jsonify
import pymysql
import boto3
import json
import socket

app = Flask(__name__)

# AWS Secrets Manager configuration
SECRET_NAME = "three-tier-app/db-credentials"
AWS_REGION = "us-east-1"

def get_db_credentials():
    client = boto3.client(
        "secretsmanager",
        region_name=AWS_REGION
    )

    response = client.get_secret_value(
        SecretId=SECRET_NAME
    )

    return json.loads(response["SecretString"])


def get_db_connection():
    db_credentials = get_db_credentials()

    return pymysql.connect(
        host=db_credentials["host"],
        user=db_credentials["username"],
        password=db_credentials["password"],
        database=db_credentials["dbname"],
        port=int(db_credentials.get("port", 3306)),
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5
    )


@app.route("/")
def home():
    connection = None

    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM employees")
            employees = cursor.fetchall()

        return jsonify({
            "server": socket.gethostname(),
            "employees": employees
        })

    except Exception as e:
        app.logger.exception("Application database request failed")
        return jsonify({"error": "Unable to retrieve employee records"}), 500

    finally:
        if connection:
            connection.close()


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "server": socket.gethostname()
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
