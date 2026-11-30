import matplotlib.pyplot as plt
import matplotlib.patches as patches


def _dibujar_apoyo(ax, x: float, y: float, tipo: str):
    if tipo == "Empotrado":
        # Muro vertical a la izquierda/derecha o bloque base
        rect = patches.Rectangle((x - 0.12, y - 0.35), 0.24, 0.70, color="#334155", zorder=4)
        ax.add_patch(rect)
    elif tipo == "Fijo":
        tri = patches.Polygon([[x, y], [x - 0.22, y - 0.32], [x + 0.22, y - 0.32]], closed=True, color="#0f766e", zorder=4)
        ax.add_patch(tri)
        ax.plot([x - 0.26, x + 0.26], [y - 0.34, y - 0.34], color="#0f766e", lw=2)
    elif tipo == "Móvil":
        tri = patches.Polygon([[x, y], [x - 0.20, y - 0.26], [x + 0.20, y - 0.26]], closed=True, color="#2563eb", zorder=4)
        ax.add_patch(tri)
        circ = patches.Circle((x, y - 0.33), 0.06, facecolor="white", edgecolor="#2563eb", lw=1.8, zorder=5)
        ax.add_patch(circ)
        ax.plot([x - 0.26, x + 0.26], [y - 0.40, y - 0.40], color="#2563eb", lw=1.8)
    else:
        # Libre: sin restricción visible
        ax.plot(x, y - 0.15, marker="x", color="#94a3b8", markersize=7)


def graficar_comportamiento_viga(tramos: list[dict], apoyos: list[str], momentos_finales: list[float]):
    n = len(tramos)
    longitudes = [float(t["L"]) for t in tramos]
    acum_x = [0.0]
    for L in longitudes:
        acum_x.append(acum_x[-1] + L)

    total_L = acum_x[-1] if acum_x[-1] > 0 else 1.0
    fig, ax = plt.subplots(figsize=(max(8, total_L * 0.7), 3.6))

    # Línea principal de la viga
    ax.plot([0, total_L], [0, 0], color="#0f172a", lw=5, solid_capstyle="butt", zorder=3)

    # Etiquetas de tramo (L y K activa)
    for i, t in enumerate(tramos):
        x_mid = 0.5 * (acum_x[i] + acum_x[i + 1])
        ax.text(
            x_mid,
            0.22,
            f"{t['Tramo']} | L={t['L']:.2f} m | K={t['K Activa']:.3f}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1e293b",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#f1f5f9", edgecolor="#cbd5e1"),
        )

    # Apoyos y etiquetas de nudos
    for k in range(n + 1):
        xk = acum_x[k]
        ap = apoyos[k] if k < len(apoyos) else "Móvil"
        _dibujar_apoyo(ax, xk, 0.0, ap)
        ax.text(
            xk,
            -0.55,
            f"N{k+1}\n({ap})",
            ha="center",
            va="top",
            fontsize=8.5,
            color="#334155",
        )

    # Momentos finales en extremos (índice 2*i = Izq, 2*i+1 = Der)
    for i in range(n):
        m_izq = momentos_finales[2 * i]
        m_der = momentos_finales[2 * i + 1]

        x_izq = acum_x[i] + 0.15 * longitudes[i]
        x_der = acum_x[i + 1] - 0.15 * longitudes[i]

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