import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sqlalchemy import create_engine
from sklearn.cluster import KMeans

# ==========================================
# CONEXIÓN AL DATA WAREHOUSE
# ==========================================

engine = create_engine(
    "mysql+mysqlconnector://root:admin@localhost/dw_tienda_dt"
)

print("Conectado al Data Warehouse")

# ==========================================
# EXTRACCIÓN DE DATOS
# ==========================================

query = """
SELECT
    f.id_fact,
    f.cantidad,
    f.subtotal,

    p.id_producto,
    p.nombre AS producto,
    p.categoria,

    c.id_cliente,
    c.nombre AS cliente,

    t.fecha,
    t.mes,
    t.anio,

    s.nombre_sucursal

FROM fact_ventas f

JOIN dim_producto p
    ON f.id_producto = p.id_producto

JOIN dim_cliente c
    ON f.id_cliente = c.id_cliente

JOIN dim_tiempo t
    ON f.id_tiempo = t.id_tiempo

JOIN dim_sucursal s
    ON f.id_sucursal = s.id_sucursal
"""

df = pd.read_sql(query, engine)

print("Datos cargados correctamente")
print(df.head())

# ==========================================
# CONFIGURACIÓN GRÁFICAS
# ==========================================

sns.set_style("whitegrid")

# ==========================================
# ANÁLISIS 1
# TOP PRODUCTOS MÁS RENTABLES
# ==========================================

productos = (
    df.groupby("producto")["subtotal"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print("\nTOP 10 PRODUCTOS MÁS RENTABLES")
print(productos)

plt.figure(figsize=(10,5))

productos.plot(kind="bar")

plt.title("Top 10 Productos Más Rentables")
plt.ylabel("Ventas")
plt.xlabel("Producto")

plt.tight_layout()

plt.show()

# ==========================================
# ANÁLISIS 2
# VENTAS POR CATEGORÍA
# ==========================================

categorias = (
    df.groupby("categoria")["subtotal"]
    .sum()
    .sort_values(ascending=False)
)

print("\nVENTAS POR CATEGORÍA")
print(categorias)

plt.figure(figsize=(8,5))

categorias.plot(kind="bar")

plt.title("Ventas por Categoría")
plt.ylabel("Ingresos")
plt.xlabel("Categoría")

plt.tight_layout()

plt.show()

# ==========================================
# ANÁLISIS 3
# ESTACIONALIDAD
# ==========================================

df["fecha"] = pd.to_datetime(df["fecha"])

ventas_mes = (
    df.groupby(
        df["fecha"].dt.month
    )["subtotal"]
    .sum()
)

print("\nVENTAS POR MES")
print(ventas_mes)

plt.figure(figsize=(8,5))

ventas_mes.plot(marker="o")

plt.title("Estacionalidad de Ventas")
plt.xlabel("Mes")
plt.ylabel("Ventas")

plt.grid()

plt.tight_layout()

plt.show()

# ==========================================
# ANÁLISIS 4
# TOP CLIENTES
# ==========================================

clientes = (
    df.groupby("cliente")["subtotal"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print("\nTOP CLIENTES")
print(clientes)

plt.figure(figsize=(10,5))

clientes.plot(kind="bar")

plt.title("Top 10 Clientes")
plt.ylabel("Monto Comprado")
plt.xlabel("Cliente")

plt.tight_layout()

plt.show()

# ==========================================
# ANÁLISIS 5
# VENTAS POR SUCURSAL
# ==========================================

sucursales = (
    df.groupby("nombre_sucursal")["subtotal"]
    .sum()
    .sort_values(ascending=False)
)

print("\nVENTAS POR SUCURSAL")
print(sucursales)

plt.figure(figsize=(6,5))

sucursales.plot(kind="bar")

plt.title("Ventas por Sucursal")
plt.ylabel("Ingresos")
plt.xlabel("Sucursal")

plt.tight_layout()

plt.show()

# ==========================================
# MINERÍA DE DATOS
# K-MEANS
# ==========================================

print("\nINICIANDO K-MEANS")

clientes_cluster = (
    df.groupby("cliente")
    .agg({
        "subtotal":"sum",
        "cantidad":"sum"
    })
)

print(clientes_cluster.head())

# ==========================================
# KMEANS
# ==========================================

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

clientes_cluster["segmento"] = (
    kmeans.fit_predict(clientes_cluster)
)

print("\nSEGMENTACIÓN TERMINADA")
print(clientes_cluster.head())

# ==========================================
# VISUALIZACIÓN CLUSTERS
# ==========================================

plt.figure(figsize=(8,6))

sns.scatterplot(
    data=clientes_cluster,
    x="cantidad",
    y="subtotal",
    hue="segmento",
    palette="Set1"
)

plt.title("Segmentación de Clientes (K-Means)")
plt.xlabel("Cantidad Comprada")
plt.ylabel("Monto Gastado")

plt.tight_layout()

plt.show()

# ==========================================
# GUARDAR RESULTADOS
# ==========================================

clientes_cluster.to_csv(
    "segmentacion_clientes.csv"
)

print("\nArchivo generado:")
print("segmentacion_clientes.csv")

# ==========================================
# RESUMEN
# ==========================================

print("\n================================")
print("ANÁLISIS FINALIZADO")
print("================================")

print(f"Registros analizados: {len(df)}")
print(f"Clientes segmentados: {len(clientes_cluster)}")