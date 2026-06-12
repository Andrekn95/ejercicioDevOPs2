import os
import time
from flask import Flask, jsonify
import psycopg2
from dotenv import load_dotenv

# Cargamos variables de entorno (útil para local, Docker usará las del compose)
load_dotenv()

app = Flask(__name__)

# --- REQUERIMIENTO: Configuración mediante Variables de Entorno ---
APP_NAME = os.getenv("APP_NAME", "Mi Aplicación DevOps")
# IMPORTANTE: Empezamos en la versión 1.0.0 como pide el examen
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")


def obtener_conexion():
    """Función con reintentos para conectar a PostgreSQL"""
    retries = 5
    while retries > 0:
        try:
            conexion = psycopg2.connect(
                host=DB_HOST,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
            )
            return conexion
        except psycopg2.OperationalError:
            retries -= 1
            time.sleep(2)
    return None


# --- REQUERIMIENTO: Ruta Principal ---
@app.route("/")
def inicio():
    conexion = obtener_conexion()

    if conexion:
        estado_conexion = "✅ Conexión Exitosa a PostgreSQL"
        conexion.close()
    else:
        estado_conexion = "❌ Error de Conexión con PostgreSQL"

    return f"""
    <h1>Nombre de la Aplicación: {APP_NAME}</h1>
    <h2>Versión Actual: {APP_VERSION}</h2>
    <hr>
    <h3>Estado de la Base de Datos:</h3>
    <p>{estado_conexion}</p>
    <br>
    <p>Para ver los productos, ve a: <a href="/productos">/productos</a></p>
    """


# --- REQUERIMIENTO: Ruta para visualizar todos los productos ---
@app.route("/productos")
def listar_productos():
    conexion = obtener_conexion()
    if not conexion:
        return (
            jsonify({"error": "No se pudo conectar a la base de datos"}),
            500,
        )

    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT id, nombre, precio, stock FROM productos;")
        filas = cursor.fetchall()
        cursor.close()
        conexion.close()

        # Convertimos el resultado en una lista de diccionarios (JSON)
        productos = []
        for fila in filas:
            productos.append(
                {
                    "id": fila[0],
                    "nombre": fila[1],
                    "precio": float(fila[2]),
                    "stock": fila[3],
                }
            )

        return jsonify(productos)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)  