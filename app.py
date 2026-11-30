import pandas as pd
import streamlit as st
from beam_plot import graficar_comportamiento_viga
from cross_engine import calcular_hardy_cross

st.set_page_config(page_title="Método de Hardy Cross — Vigas Continuas", layout="wide")
st.title("MÉTODO DE HARDY CROSS | VIGAS CONTINUAS")
st.caption("Unidades de referencia: kN, m, kN·m | FD: distribución en el extremo; FT: transporte al opuesto")

col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    num_tramos = st.number_input("Número de tramos (1 a 10)", min_value=1, max_value=10, value=3, step=1)
with col2:
    num_iteraciones = st.number_input("Iteraciones (1 a 20)", min_value=1, max_value=20, value=3, step=1)
with col3:
    st.info("Nota: Apoyos intermedios articulados/móviles representan viga continua sin rótula interna ni traslación de nudos.")

nodos_labels = [chr(ord("A") + k) for k in range(num_tramos + 1)]

# Datos de referencia de Hardy_Cross_Referencia.xlsx (3 tramos, 3 iteraciones)
ref_tramos = [
    {"Tramo": "AB", "L (m)": 6.5, "E (kN/m²)": 0.0, "I (m⁴)": 0.0, "K izq.": 0.0, "K der.": 0.0, "FD izq.": 0.0,   "FD der.": 0.481, "FT izq.": 0.5, "FT der.": 0.5, "MEP izq.": 15.84, "MEP der.": -15.84},
    {"Tramo": "BC", "L (m)": 6.0, "E (kN/m²)": 0.0, "I (m⁴)": 0.0, "K izq.": 0.0, "K der.": 0.0, "FD izq.": 0.519, "FD der.": 0.539, "FT izq.": 0.5, "FT der.": 0.5, "MEP izq.": 19.12, "MEP der.": -19.12},
    {"Tramo": "CD", "L (m)": 7.0, "E (kN/m²)": 0.0, "I (m⁴)": 0.0, "K izq.": 0.0, "K der.": 0.0, "FD izq.": 0.461, "FD der.": 0.0,   "FT izq.": 0.5, "FT der.": 0.5, "MEP izq.": 18.37, "MEP der.": -18.37},
]
ref_apoyos = ["Empotrado", "Fijo (articulado)", "Fijo (articulado)", "Empotrado"]

filas_tramos = []
for i in range(num_tramos):
    tramo_cod = f"{nodos_labels[i]}{nodos_labels[i+1]}"
    if i < len(ref_tramos):
        item = dict(ref_tramos[i])
        item["Tramo"] = tramo_cod
        filas_tramos.append(item)
    else:
        filas_tramos.append({
            "Tramo": tramo_cod,
            "L (m)": 5.0,
            "E (kN/m²)": 0.0,
            "I (m⁴)": 0.0,
            "K izq.": 0.0,
            "K der.": 0.0,
            "FD izq.": 0.5,
            "FD der.": 0.5,
            "FT izq.": 0.5,
            "FT der.": 0.5,
            "MEP izq.": 0.0,
            "MEP der.": 0.0,
        })

st.subheader("02 / Datos Manuales por Tramo")
df_tramos_edit = st.data_editor(
    pd.DataFrame(filas_tramos),
    width="stretch",
    hide_index=True,
    disabled=["Tramo"],
    key="editor_tramos_hc",
)

st.subheader("Apoyos por Nudo")
filas_apoyos = []
for k, nd in enumerate(nodos_labels):
    ap_def = ref_apoyos[k] if k < len(ref_apoyos) else ("Empotrado" if k == num_tramos else "Fijo (articulado)")
    filas_apoyos.append({"Nudo": nd, "Apoyo": ap_def})

df_apoyos_edit = st.data_editor(
    pd.DataFrame(filas_apoyos),
    width="stretch",
    hide_index=True,
    disabled=["Nudo"],
    column_config={
        "Apoyo": st.column_config.SelectboxColumn(
            "Apoyo",
            options=["Empotrado", "Fijo (articulado)", "Móvil", "Libre"],
            required=True,
        )
    },
    key="editor_apoyos_hc",
)

tramos_input = df_tramos_edit.to_dict(orient="records")
apoyos_input = df_apoyos_edit["Apoyo"].tolist()
res = calcular_hardy_cross(num_tramos, num_iteraciones, tramos_input, apoyos_input)

st.subheader("Control de Equilibrio")
m1, m2, m3 = st.columns(3)
m1.metric("Residual máx.", f"{res['residual_max']:.6f}")
m2.metric("Estado", res["estado"])
m3.metric("Iteraciones aplicadas", num_iteraciones)

c_fd, c_eq = st.columns(2)
with c_fd:
    st.markdown("**Verificación de FD por nudo**")
    st.dataframe(
        pd.DataFrame(res["verif_fd_nudos"])[["Nudo", "Apoyo", "Suma FD", "Estado FD"]],
        width="stretch",
        hide_index=True,
    )
with c_eq:
    st.markdown("**Equilibrio y residual por nudo**")
    st.dataframe(
        pd.DataFrame(res["equilibrio_nudos"])[["Nudo", "Σ M Final", "Residual"]],
        width="stretch",
        hide_index=True,
    )

st.subheader("01 / Comportamiento de la Viga (Esquema, Apoyos y Momentos Finales)")
fig_viga = graficar_comportamiento_viga(res["tramos"], res["nodos"], res["apoyos"], res["momentos_finales"])
st.pyplot(fig_viga, width="stretch")

st.subheader("03 / Distribución y Transporte — Ciclos Simultáneos")
ext_cols = res["ext_labels"]
filas_tabla = [
    {"Concepto": "FD", **{ext_cols[j]: round(res["fd"][j], 4) for j in range(len(ext_cols))}},
    {"Concepto": "MEP inicial", **{ext_cols[j]: round(res["mep_inicial"][j], 4) for j in range(len(ext_cols))}},
    {"Concepto": "MOMENTOS FINALES", **{ext_cols[j]: round(res["momentos_finales"][j], 6) for j in range(len(ext_cols))}},
]

for c in res["ciclos"]:
    filas_tabla.append({
        "Concepto": f"Distribución {c['ciclo']}",
        **{ext_cols[j]: round(c["distribucion"][j], 6) for j in range(len(ext_cols))},
    })
    filas_tabla.append({
        "Concepto": f"Transporte {c['ciclo']}",
        **{ext_cols[j]: round(c["transporte"][j], 6) for j in range(len(ext_cols))},
    })

st.dataframe(pd.DataFrame(filas_tabla), width="stretch", hide_index=True)