import pandas as pd
import streamlit as st
from beam_plot import graficar_comportamiento_viga
from cross_engine import calcular_cross_fd_manual

st.set_page_config(page_title="Método de Cross — FD Manual", layout="wide")
st.title("Análisis de Vigas Continuas — Método de Cross (FD Manual)")
st.caption("Convención de momentos en extremos de barra: Antihorario (+) / Horario (-)")

# 1. Parámetros generales
col1, col2 = st.columns(2)
with col1:
    num_tramos = st.number_input("Número de Tramos (1 a 8)", min_value=1, max_value=8, value=3, step=1)
with col2:
    num_ciclos = st.number_input("Número de Ciclos Cross (1 a 10)", min_value=1, max_value=10, value=6, step=1)

# Datos iniciales de ejemplo (3 tramos)
base_tramos = [
    {"Tramo": "T1", "L": 5.0, "E": 1.0, "I": 1.0, "K Manual": 0.0, "MEP Izq (+)": 5.0, "MEP Der (-)": -5.0},
    {"Tramo": "T2", "L": 6.0, "E": 1.0, "I": 1.0, "K Manual": 0.0, "MEP Izq (+)": 9.0, "MEP Der (-)": -9.0},
    {"Tramo": "T3", "L": 5.0, "E": 1.0, "I": 1.0, "K Manual": 0.0, "MEP Izq (+)": 4.167, "MEP Der (-)": -4.167},
]

filas_tramos = []
for i in range(num_tramos):
    if i < len(base_tramos):
        filas_tramos.append(base_tramos[i])
    else:
        filas_tramos.append({
            "Tramo": f"T{i+1}",
            "L": 5.0,
            "E": 1.0,
            "I": 1.0,
            "K Manual": 0.0,
            "MEP Izq (+)": 0.0,
            "MEP Der (-)": 0.0,
        })

st.subheader("1. Propiedades de los Tramos y MEP Manuales")
df_tramos_edit = st.data_editor(
    pd.DataFrame(filas_tramos),
    width="stretch",
    hide_index=True,
    disabled=["Tramo"],
    key="editor_tramos",
)

# 2. Apoyos y Factor de Distribución (FD) manual por extremo
col_ap, col_fd = st.columns([1, 2])

with col_ap:
    st.subheader("2. Apoyos en Nudos")
    base_apoyos = ["Empotrado", "Fijo", "Móvil", "Fijo"]
    filas_apoyos = []
    for k in range(num_tramos + 1):
        ap_def = base_apoyos[k] if k < len(base_apoyos) else "Móvil"
        filas_apoyos.append({"Nudo": f"N{k+1}", "Tipo de Apoyo": ap_def})

    df_apoyos_edit = st.data_editor(
        pd.DataFrame(filas_apoyos),
        width="stretch",
        hide_index=True,
        disabled=["Nudo"],
        column_config={
            "Tipo de Apoyo": st.column_config.SelectboxColumn(
                "Tipo de Apoyo",
                options=["Empotrado", "Fijo", "Móvil", "Libre"],
                required=True,
            )
        },
        key="editor_apoyos",
    )

with col_fd:
    st.subheader("3. Factor de Distribución (FD) Manual por Extremo")
    base_fd = [0.0, 0.545, 0.455, 0.455, 0.545, 1.0]
    extremos_labels = []
    for i in range(num_tramos):
        extremos_labels.append(f"T{i+1}-Izq")
        extremos_labels.append(f"T{i+1}-Der")

    filas_fd = []
    for idx, lbl in enumerate(extremos_labels):
        fd_val = base_fd[idx] if idx < len(base_fd) else 0.5
        filas_fd.append({"Extremo": lbl, "FD Manual": fd_val})

    df_fd_edit = st.data_editor(
        pd.DataFrame(filas_fd),
        width="stretch",
        hide_index=True,
        disabled=["Extremo"],
        key="editor_fd",
    )

# 3. Ejecutar cálculo
tramos_input = df_tramos_edit.to_dict(orient="records")
fds_input = df_fd_edit["FD Manual"].tolist()
res = calcular_cross_fd_manual(num_tramos, num_ciclos, tramos_input, fds_input)

st.subheader("4. Rigideces Calculadas y Verificación en Nudos")
c1, c2 = st.columns(2)
with c1:
    st.markdown("**Rigideces por tramo**")
    st.dataframe(
        pd.DataFrame(res["tramos"])[["Tramo", "Nudo Izq", "Nudo Der", "L", "K Calc.", "K Activa"]],
        width="stretch",
        hide_index=True,
    )
with c2:
    st.markdown("**Verificación de Σ FD y Equilibrio Final (Σ M)**")
    df_verif = pd.DataFrame(res["verif_fd_nudos"]).merge(
        pd.DataFrame(res["equilibrio_nudos"]), on="Nudo"
    )
    st.dataframe(df_verif, width="stretch", hide_index=True)

# 4b. Comportamiento de la viga
st.subheader("4b. Comportamiento de la Viga (Apoyos y Momentos Finales)")
apoyos_lista = df_apoyos_edit["Tipo de Apoyo"].tolist()
fig_viga = graficar_comportamiento_viga(res["tramos"], apoyos_lista, res["momentos_finales"])
st.pyplot(fig_viga, width="stretch")

# 5. Tabla iterativa de Cross
st.subheader("5. Tabla Iterativa de Distribución y Transporte")
cols_ext = []
for i in range(num_tramos):
    cols_ext.append(f"T{i+1}-Izq")
    cols_ext.append(f"T{i+1}-Der")

filas_iter = []
filas_iter.append({"Paso": "MEP Inicial (Manual)", **{cols_ext[j]: round(res["mep_inicial"][j], 4) for j in range(len(cols_ext))}})

for c in res["ciclos"]:
    filas_iter.append({
        "Paso": f"Ciclo {c['ciclo']} — Distribución",
        **{cols_ext[j]: round(c["distribucion"][j], 4) for j in range(len(cols_ext))},
    })
    filas_iter.append({
        "Paso": f"Ciclo {c['ciclo']} — Transporte (0.5)",
        **{cols_ext[j]: round(c["transporte"][j], 4) for j in range(len(cols_ext))},
    })

filas_iter.append({
    "Paso": "MOMENTO FINAL EN EXTREMO",
    **{cols_ext[j]: round(res["momentos_finales"][j], 4) for j in range(len(cols_ext))},
})

st.dataframe(pd.DataFrame(filas_iter), width="stretch", hide_index=True)