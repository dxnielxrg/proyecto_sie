from faker import Faker
import mysql.connector
import random
from datetime import datetime, timedelta

fake = Faker('es_MX')

conexion = mysql.connector.connect(
    host="localhost",
    user="root",
    password="admin",
    database="tienda_dt"
)

cursor = conexion.cursor()

# =========================
# PROVEEDORES
# =========================

for _ in range(20):
    cursor.execute("""
        INSERT INTO proveedores(nombre, telefono, correo)
        VALUES (%s,%s,%s)
    """, (
        fake.company(),
        fake.phone_number(),
        fake.email()
    ))

conexion.commit()

# =========================
# PRODUCTOS
# =========================

# GENERAR PRODUCTOS

productos_reales = [
    ("Coca Cola 600ml", "Bebidas"),
    ("Coca Cola 2L", "Bebidas"),
    ("Pepsi 600ml", "Bebidas"),
    ("Sprite 600ml", "Bebidas"),
    ("Fanta Naranja", "Bebidas"),
    ("Agua Bonafont 1L", "Bebidas"),
    ("Leche Lala 1L", "Lácteos"),
    ("Leche Alpura 1L", "Lácteos"),
    ("Yogurt Danone", "Lácteos"),
    ("Queso Oaxaca", "Lácteos"),
    ("Crema Lala", "Lácteos"),
    ("Pan Bimbo", "Panadería"),
    ("Pan Integral Bimbo", "Panadería"),
    ("Donas Bimbo", "Panadería"),
    ("Roles de Canela", "Panadería"),
    ("Galletas Oreo", "Botanas"),
    ("Galletas Marías", "Botanas"),
    ("Sabritas Original", "Botanas"),
    ("Doritos Nacho", "Botanas"),
    ("Cheetos", "Botanas"),
    ("Ruffles Queso", "Botanas"),
    ("Arroz Verde Valle", "Abarrotes"),
    ("Frijol Negro", "Abarrotes"),
    ("Azúcar Zulka", "Abarrotes"),
    ("Aceite Capullo", "Abarrotes"),
    ("Sal La Fina", "Abarrotes"),
    ("Atún Dolores", "Abarrotes"),
    ("Mayonesa McCormick", "Abarrotes"),
    ("Catsup Heinz", "Abarrotes"),
    ("Jabón Zote", "Limpieza"),
    ("Detergente Ariel", "Limpieza"),
    ("Cloro Cloralex", "Limpieza"),
    ("Suavizante Ensueño", "Limpieza"),
    ("Fabuloso Lavanda", "Limpieza"),
    ("Shampoo Pantene", "Higiene"),
    ("Shampoo Head & Shoulders", "Higiene"),
    ("Papel Higiénico Regio", "Higiene"),
    ("Pasta Dental Colgate", "Higiene"),
    ("Cepillo Dental Oral-B", "Higiene"),
    ("Desodorante Axe", "Higiene")
]

for i in range(300):

    nombre, categoria = random.choice(productos_reales)

    precio = round(random.uniform(10, 500), 2)

    stock = random.randint(10, 500)

    proveedor = random.randint(1, 20)

    cursor.execute("""
        INSERT INTO productos
        (nombre,categoria,precio,stock,id_proveedor)
        VALUES (%s,%s,%s,%s,%s)
    """,
    (nombre,categoria,precio,stock,proveedor))

conexion.commit()

# =========================
# CLIENTES
# =========================

for _ in range(500):

    cursor.execute("""
        INSERT INTO clientes
        (nombre,telefono,correo)
        VALUES (%s,%s,%s)
    """, (
        fake.name(),
        fake.phone_number(),
        fake.email()
    ))

conexion.commit()

# =========================
# EMPLEADOS
# =========================

puestos = [
    "Cajero",
    "Supervisor",
    "Almacenista",
    "Gerente"
]

for _ in range(15):

    cursor.execute("""
        INSERT INTO empleados
        (nombre,puesto,salario)
        VALUES (%s,%s,%s)
    """, (
        fake.name(),
        random.choice(puestos),
        round(random.uniform(7000,18000),2)
    ))

conexion.commit()

# =========================
# VENTAS
# =========================

inicio = datetime.now() - timedelta(days=180)

for i in range(8000):

    fecha = inicio + timedelta(
        days=random.randint(0,180),
        hours=random.randint(0,23),
        minutes=random.randint(0,59)
    )

    cursor.execute("""
        INSERT INTO ventas
        (fecha,id_cliente,id_empleado,total)
        VALUES (%s,%s,%s,%s)
    """, (
        fecha,
        random.randint(1,500),
        random.randint(1,15),
        round(random.uniform(50,1500),2)
    ))

conexion.commit()

# =========================
# DETALLE VENTA
# =========================

for venta in range(1,8001):

    cantidad_productos = random.randint(1,10)

    for _ in range(cantidad_productos):

        cursor.execute("""
            INSERT INTO detalle_venta
            (id_venta,id_producto,cantidad,subtotal)
            VALUES (%s,%s,%s,%s)
        """, (
            venta,
            random.randint(1,300),
            random.randint(1,5),
            round(random.uniform(10,500),2)
        ))

conexion.commit()

# =========================
# PEDIDOS A PROVEEDORES
# =========================

for _ in range(500):

    fecha = inicio + timedelta(
        days=random.randint(0,180)
    )

    cursor.execute("""
        INSERT INTO pedidos_proveedor
        (fecha,id_proveedor,total)
        VALUES (%s,%s,%s)
    """, (
        fecha.date(),
        random.randint(1,20),
        round(random.uniform(1000,15000),2)
    ))

conexion.commit()

cursor.close()
conexion.close()

print("Datos generados correctamente")