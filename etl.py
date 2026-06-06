import pandas as pd
import random
from sqlalchemy import create_engine

# =====================================
# CONEXIONES
# =====================================

engine_oltp = create_engine(
    "mysql+mysqlconnector://root:admin@localhost/tienda_dt"
)

engine_dw = create_engine(
    "mysql+mysqlconnector://root:admin@localhost/dw_tienda_dt"
)

print("Conexiones establecidas")

# =====================================
# EXTRACT
# =====================================

print("Extrayendo datos...")

df_productos = pd.read_sql(
    "SELECT * FROM productos",
    engine_oltp
)

df_clientes = pd.read_sql(
    "SELECT * FROM clientes",
    engine_oltp
)

df_ventas = pd.read_sql(
    "SELECT * FROM ventas",
    engine_oltp
)

df_detalle = pd.read_sql(
    "SELECT * FROM detalle_venta",
    engine_oltp
)

print("Datos extraídos correctamente")

# =====================================
# TRANSFORM
# =====================================

print("Transformando dimensiones...")

# =====================================
# DIM_PRODUCTO
# =====================================

dim_producto = df_productos[
    [
        "id_producto",
        "nombre",
        "categoria",
        "precio"
    ]
].copy()

dim_producto.drop_duplicates(inplace=True)

# =====================================
# DIM_CLIENTE
# =====================================

dim_cliente = df_clientes[
    [
        "id_cliente",
        "nombre"
    ]
].copy()

dim_cliente.drop_duplicates(inplace=True)

# =====================================
# DIM_TIEMPO
# =====================================

fechas = pd.DataFrame()

fechas["fecha"] = pd.to_datetime(
    df_ventas["fecha"]
).dt.date

fechas["dia"] = pd.to_datetime(
    fechas["fecha"]
).dt.day

fechas["mes"] = pd.to_datetime(
    fechas["fecha"]
).dt.month

fechas["anio"] = pd.to_datetime(
    fechas["fecha"]
).dt.year

fechas["trimestre"] = pd.to_datetime(
    fechas["fecha"]
).dt.quarter

fechas["nombre_mes"] = pd.to_datetime(
    fechas["fecha"]
).dt.month_name()

dim_tiempo = fechas.drop_duplicates()

dim_tiempo = dim_tiempo.reset_index(
    drop=True
)

dim_tiempo["id_tiempo"] = (
    dim_tiempo.index + 1
)

dim_tiempo = dim_tiempo[
    [
        "id_tiempo",
        "fecha",
        "dia",
        "mes",
        "anio",
        "trimestre",
        "nombre_mes"
    ]
]

# =====================================
# DIM_SUCURSAL
# =====================================

dim_sucursal = pd.DataFrame({
    "id_sucursal": [1, 2, 3],
    "nombre_sucursal": [
        "Centro",
        "Norte",
        "Sur"
    ],
    "ciudad": [
        "Toluca",
        "Toluca",
        "Toluca"
    ]
})

print("Dimensiones creadas")

# =====================================
# FACT_VENTAS
# =====================================

print("Construyendo fact_ventas...")

fact_ventas = pd.merge(
    df_detalle,
    df_ventas,
    on="id_venta"
)

fact_ventas = fact_ventas[
    [
        "id_producto",
        "id_cliente",
        "cantidad",
        "subtotal",
        "fecha"
    ]
].copy()

fact_ventas["fecha"] = pd.to_datetime(
    fact_ventas["fecha"]
).dt.date

# =====================================
# MAPEO TIEMPO
# =====================================

mapa_tiempo = dict(
    zip(
        dim_tiempo["fecha"],
        dim_tiempo["id_tiempo"]
    )
)

fact_ventas["id_tiempo"] = (
    fact_ventas["fecha"]
    .map(mapa_tiempo)
)

# =====================================
# SUCURSAL SIMULADA
# =====================================

fact_ventas["id_sucursal"] = [
    random.randint(1, 3)
    for _ in range(len(fact_ventas))
]

fact_ventas = fact_ventas[
    [
        "id_producto",
        "id_cliente",
        "id_tiempo",
        "id_sucursal",
        "cantidad",
        "subtotal"
    ]
]

print("Tabla de hechos creada")

# =====================================
# LOAD
# =====================================

print("Cargando datos al DW...")

# Limpiar tablas antes de cargar
with engine_dw.begin() as conn:

    conn.exec_driver_sql(
        "SET FOREIGN_KEY_CHECKS = 0"
    )

    conn.exec_driver_sql(
        "TRUNCATE TABLE fact_ventas"
    )

    conn.exec_driver_sql(
        "TRUNCATE TABLE dim_producto"
    )

    conn.exec_driver_sql(
        "TRUNCATE TABLE dim_cliente"
    )

    conn.exec_driver_sql(
        "TRUNCATE TABLE dim_tiempo"
    )

    conn.exec_driver_sql(
        "TRUNCATE TABLE dim_sucursal"
    )

    conn.exec_driver_sql(
        "SET FOREIGN_KEY_CHECKS = 1"
    )

# =====================================
# CARGAR DIMENSIONES
# =====================================

dim_producto.to_sql(
    "dim_producto",
    engine_dw,
    if_exists="append",
    index=False
)

dim_cliente.to_sql(
    "dim_cliente",
    engine_dw,
    if_exists="append",
    index=False
)

dim_tiempo.to_sql(
    "dim_tiempo",
    engine_dw,
    if_exists="append",
    index=False
)

dim_sucursal.to_sql(
    "dim_sucursal",
    engine_dw,
    if_exists="append",
    index=False
)

# =====================================
# CARGAR FACT
# =====================================

fact_ventas.to_sql(
    "fact_ventas",
    engine_dw,
    if_exists="append",
    index=False
)

print("=================================")
print("ETL COMPLETADO")
print("=================================")

print(f"Productos: {len(dim_producto)}")
print(f"Clientes: {len(dim_cliente)}")
print(f"Tiempo: {len(dim_tiempo)}")
print(f"Sucursales: {len(dim_sucursal)}")
print(f"Fact ventas: {len(fact_ventas)}")