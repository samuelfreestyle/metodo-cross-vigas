import matplotlib.patches as patches
import matplotlib.pyplot as plt


def _dibujar_apoyo(ax, x: float, y: float, tipo: str):
    if tipo == "Empotrado":
        rect = patches.Rectangle((x - 0.14, y - 0.36), 0.28, 0.72, color="#334155", zorder=4)
        ax.add_patch(rect)
    elif "Fijo" in tipo:
        tri = patches.Polygon([[x, y], [x - 0.24, y - 0.32], [x + 0.24, y - 0.32]], closed=True, color="#0f766e", zorder=4)
        ax.add_patch(tri)
        ax.plot([x - 0.28, x + 0.28], [y - 0.35, y - 0.35], color="#0f766e", lw=2)
    elif "Móvil" in tipo or "Movil" in tipo:
        tri = patches.Polygon([[x, y], [x - 0.22, y - 0.26], [x + 0.22, y - 0.26]], closed=True, color="#2563eb", zorder=4)
        ax.add_patch(tri)
        circ = patches.Circle((x, y - 0.33), 0.06, facecolor="white", edgecolor="#2563eb", lw=1.8, zorder=5)
        ax.add_patch(circ)
        ax.plot([x - 0.28, x + 0.28], [y - 0.40, y - 0.40], color="#2563eb", lw=1.8)
    else:
        ax.plot(x, y - 0.15, marker="x", color="#94a3b8", markersize=7)


def graficar_comportamiento_viga(tramos: list[dict], nodos: list[str], apoyos: list[str], momentos_finales: list[float]):
    n = len(tramos)
    longitudes = [float(t["L (m)"]) if float(t["L (m)"]) > 0 else 5.0 for t in tramos]
    acum_x = [0.0]
    for L in longitudes:
        acum_x.append(acum_x[-1] + L)

    total_L = acum_x[-1] if acum_x[-1] > 0 else 1.0
    fig, ax = plt.subplots(figsize=(max(8.5, total_L * 0.65), 3.7))

    ax.plot([0, total_L], [0, 0], color="#0f172a", lw=5, solid_capstyle="butt", zorder=3)

    for i, t in enumerate(tramos):
        x_mid = 0.5 * (acum_x[i] + acum_x[i + 1])
        ax.text(
            x_mid,
            0.22,
            f"{t['Tramo']} | L={float(t['L (m)']):.2f} m",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1e293b",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#f1f5f9", edgecolor="#cbd5e1"),
        )

    for k in range(n + 1):
        xk = acum_x[k]
        ap = apoyos[k] if k < len(apoyos) else "Fijo (articulado)"
        _dibujar_apoyo(ax, xk, 0.0, ap)
        ax.text(
            xk,
            -0.55,
            f"Nudo {nodos[k]}\n({ap})",
            ha="center",
            va="top",
            fontsize=8.5,
            color="#334155",
        )

    for i in range(n):
        m_izq = momentos_finales[2 * i]
        m_der = momentos_finales[2 * i + 1]

        x_izq = acum_x[i] + 0.16 * longitudes[i]
        x_der = acum_x[i + 1] - 0.16 * longitudes[i]

        sentido_izq = "↻ (+)" if m_izq >= 0 else "↺ (-)"
        sentido_der = "↻ (+)" if m_der >= 0 else "↺ (-)"

        ax.text(
            x_izq,
            0.62,
            f"M={m_izq:.2f}\n{sentido_izq}",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#b45309",
            fontweight="bold",
        )
        ax.text(
            x_der,
            0.62,
            f"M={m_der:.2f}\n{sentido_der}",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#991b1b",
            fontweight="bold",
        )

    ax.set_xlim(-0.08 * total_L, 1.08 * total_L)
    ax.set_ylim(-1.15, 1.25)
    ax.axis("off")
    plt.tight_layout()
    return fig