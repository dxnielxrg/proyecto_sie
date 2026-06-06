import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

# ==========================================
# CONFIGURACIÓN DE LA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Dashboard BI - Tienda Abarrotera",
    layout="wide"
)

# ==========================================
# CONEXIÓN A MYSQL
# ==========================================

@st.cache_data
def cargar_datos():

    engine = create_engine(
        "mysql+mysqlconnector://root:admin@localhost/dw_tienda_dt"
    )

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

    df["fecha"] = pd.to_datetime(df["fecha"])

    return df


df = cargar_datos()

# ==========================================
# TÍTULO
# ==========================================

st.title("📊 Dashboard BI - Tienda Abarrotera")

st.markdown(
    "Sistema de apoyo para la toma de decisiones (DSS)"
)

# ==========================================
# FILTROS
# ==========================================

st.sidebar.header("Filtros")

# Sucursal

sucursales = st.sidebar.multiselect(
    "Sucursal",
    options=sorted(df["nombre_sucursal"].unique()),
    default=sorted(df["nombre_sucursal"].unique())
)

# Categoría

categorias = st.sidebar.multiselect(
    "Categoría",
    options=sorted(df["categoria"].unique()),
    default=sorted(df["categoria"].unique())
)

# Año

anios = st.sidebar.multiselect(
    "Año",
    options=sorted(df["anio"].unique()),
    default=sorted(df["anio"].unique())
)

# ==========================================
# APLICAR FILTROS
# ==========================================

df_filtrado = df[
    (df["nombre_sucursal"].isin(sucursales)) &
    (df["categoria"].isin(categorias)) &
    (df["anio"].isin(anios))
]

# ==========================================
# KPIs
# ==========================================

ventas_totales = df_filtrado["subtotal"].sum()

clientes_unicos = df_filtrado["cliente"].nunique()

productos_unicos = df_filtrado["producto"].nunique()

ticket_promedio = df_filtrado["subtotal"].mean()

# ==========================================
# MOSTRAR KPIs
# ==========================================

st.subheader("Indicadores Clave (KPIs)")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Ventas Totales",
        f"${ventas_totales:,.2f}"
    )

with col2:
    st.metric(
        "Clientes",
        clientes_unicos
    )

with col3:
    st.metric(
        "Productos",
        productos_unicos
    )

with col4:
    st.metric(
        "Ticket Promedio",
        f"${ticket_promedio:,.2f}"
    )

# ==========================================
# GRÁFICA 1
# VENTAS POR CATEGORÍA
# ==========================================

st.subheader("Ventas por Categoría")

ventas_categoria = (
    df_filtrado
    .groupby("categoria")["subtotal"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(ventas_categoria)

# ==========================================
# GRÁFICA 2
# VENTAS POR MES
# ==========================================

st.subheader("Ventas por Mes")

ventas_mes = (
    df_filtrado
    .groupby("mes")["subtotal"]
    .sum()
)

st.line_chart(ventas_mes)

# ==========================================
# GRÁFICA 3
# VENTAS POR SUCURSAL
# ==========================================

st.subheader("Ventas por Sucursal")

ventas_sucursal = (
    df_filtrado
    .groupby("nombre_sucursal")["subtotal"]
    .sum()
)

st.bar_chart(ventas_sucursal)

# ==========================================
# TOP PRODUCTOS
# ==========================================

st.subheader("Top 10 Productos Más Rentables")

top_productos = (
    df_filtrado
    .groupby("producto")["subtotal"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.bar_chart(top_productos)

# ==========================================
# TOP CLIENTES
# ==========================================

st.subheader("Top 10 Clientes")

top_clientes = (
    df_filtrado
    .groupby("cliente")["subtotal"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.bar_chart(top_clientes)

# ==========================================
# TABLA DETALLADA
# ==========================================

st.subheader("Detalle de Ventas")

st.dataframe(
    df_filtrado,
    use_container_width=True
)

# ==========================================
# RESUMEN
# ==========================================

st.subheader("Resumen")

st.write(
    f"Registros analizados: {len(df_filtrado):,}"
)