import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(page_title="MaterialMAP demo", layout="wide")

# --------------------------
# przykładowa baza materiałów
# --------------------------
data = {
    "material":[
        "Steel S235","Steel S355","Al 6061",
        "Al 7075","Ti6Al4V","Copper",
        "Concrete","Glass","Rubber","Epoxy"
    ],

    "density":[7850,7850,2700,2810,4430,8960,2400,2500,1100,1200],

    "E":[210e9,210e9,69e9,71e9,113e9,110e9,30e9,70e9,0.01e9,3e9],

    "yield_strength":[
        235e6,355e6,276e6,503e6,880e6,70e6,40e6,50e6,5e6,60e6
    ],

    "class":[
        "Steel","Steel","Aluminium",
        "Aluminium","Titanium","Metal",
        "Ceramic","Glass","Polymer","Polymer"
    ]
}

df = pd.DataFrame(data)

# --------------------------
# PANEL BOCZNY (jak materialmap)
# --------------------------

st.sidebar.title("Filters")

selected_class = st.sidebar.multiselect(
    "Material class",
    df["class"].unique(),
    default=df["class"].unique()
)

df = df[df["class"].isin(selected_class)]

search = st.sidebar.text_input("Search material")

if search:
    df = df[df["material"].str.contains(search, case=False)]

# log scale
log_x = st.sidebar.checkbox("log X axis")
log_y = st.sidebar.checkbox("log Y axis")

# --------------------------
# GŁÓWNY PANEL
# --------------------------

st.title("MaterialMAP demo")
st.write("Interactive material database")

col1, col2 = st.columns(2)

with col1:
    x_axis = st.selectbox(
        "X axis",
        ["density","E","yield_strength"]
    )

with col2:
    y_axis = st.selectbox(
        "Y axis",
        ["E","density","yield_strength"],
        index=0
    )

# wykres Ashby
fig = px.scatter(
    df,
    x=x_axis,
    y=y_axis,
    color="class",
    hover_name="material",
    size="yield_strength",
)

# skala log
if log_x:
    fig.update_xaxes(type="log")

if log_y:
    fig.update_yaxes(type="log")

fig.update_layout(
    height=600
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------
# tabela danych
# --------------------------

st.subheader("Material table")

st.dataframe(
    df,
    use_container_width=True
)

# --------------------------
# informacje
# --------------------------

st.info(
"""
Można podmienić dane na własne:

df = pd.read_csv("materials.csv")

kolumny przykładowe:
material
density
E
yield_strength
class
"""
)