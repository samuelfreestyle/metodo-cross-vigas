def calcular_hardy_cross(
    num_tramos: int,
    num_iteraciones: int,
    tramos: list[dict],
    apoyos: list[str],
) -> dict:
    n = max(1, min(10, int(num_tramos)))
    iters = max(1, min(20, int(num_iteraciones)))
    nodos = [chr(ord("A") + k) for k in range(n + 1)]
    apoyos_activos = [
        apoyos[k] if k < len(apoyos) else ("Empotrado" if k in (0, n) else "Fijo (articulado)")
        for k in range(n + 1)
    ]

    tramos_calc = []
    ext_labels = []
    fd = []
    ft_izq = []
    ft_der = []
    mep_inicial = []

    for i in range(n):
        t = tramos[i] if i < len(tramos) else {}
        u_izq = nodos[i]
        u_der = nodos[i + 1]

        L = float(t.get("L (m)", 5.0) or 0.0)
        E = float(t.get("E (kN/m²)", 0.0) or 0.0)
        I = float(t.get("I (m⁴)", 0.0) or 0.0)

        k_calc = (E * I / L) if (L > 0 and E > 0 and I > 0) else 0.0
        k_izq_val = t.get("K izq.")
        k_der_val = t.get("K der.")
        k_izq_act = float(k_izq_val) if (k_izq_val is not None and str(k_izq_val).strip() != "" and float(k_izq_val) != 0.0) else k_calc
        k_der_act = float(k_der_val) if (k_der_val is not None and str(k_der_val).strip() != "" and float(k_der_val) != 0.0) else k_calc

        fd_i = float(t.get("FD izq.", 0.0) or 0.0)
        fd_d = float(t.get("FD der.", 0.0) or 0.0)
        fti = float(t.get("FT izq.", 0.5) if t.get("FT izq.") is not None else 0.5)
        ftd = float(t.get("FT der.", 0.5) if t.get("FT der.") is not None else 0.5)
        m_i = float(t.get("MEP izq.", 0.0) or 0.0)
        m_d = float(t.get("MEP der.", 0.0) or 0.0)

        tramos_calc.append({
            "Tramo": f"{u_izq}{u_der}",
            "Nudo Izq": u_izq,
            "Nudo Der": u_der,
            "Apoyo Izq": apoyos_activos[i],
            "Apoyo Der": apoyos_activos[i + 1],
            "L (m)": L,
            "E (kN/m²)": E,
            "I (m⁴)": I,
            "K Calc.": k_calc,
            "K izq.": k_izq_act,
            "K der.": k_der_act,
            "FD izq.": fd_i,
            "FD der.": fd_d,
            "FT izq.": fti,
            "FT der.": ftd,
            "MEP izq.": m_i,
            "MEP der.": m_d,
        })

        ext_labels.extend([f"{u_izq}{u_der}", f"{u_der}{u_izq}"])
        fd.extend([fd_i, fd_d])
        ft_izq.append(fti)
        ft_der.append(ftd)
        mep_inicial.extend([m_i, m_d])

    num_ext = 2 * n

    def extremos_en_nudo(k: int) -> list[int]:
        if k == 0:
            return [0]
        if k == n:
            return [2 * n - 1]
        return [2 * k - 1, 2 * k]

    verif_fd_nudos = []
    for k in range(n + 1):
        idxs = extremos_en_nudo(k)
        suma_fd = sum(fd[idx] for idx in idxs)
        objetivo = 0.0 if apoyos_activos[k] == "Empotrado" else 1.0
        error_fd = abs(suma_fd - objetivo)
        verif_fd_nudos.append({
            "Nudo": nodos[k],
            "Apoyo": apoyos_activos[k],
            "Suma FD": round(suma_fd, 4),
            "Error FD": error_fd,
            "Estado FD": "OK" if error_fd <= 1e-6 else "Revisar",
        })

    acumulados = list(mep_inicial)
    historial_ciclos = []

    for c in range(1, iters + 1):
        dist = [0.0] * num_ext
        for k in range(n + 1):
            if apoyos_activos[k] == "Empotrado":
                continue
            idxs = extremos_en_nudo(k)
            m_nudo = sum(acumulados[idx] for idx in idxs)
            for idx in idxs:
                dist[idx] = -m_nudo * fd[idx]

        # Transporte: desde extremo opuesto al extremo actual usando FT izq / FT der del tramo
        trans = [0.0] * num_ext
        for i in range(n):
            izq = 2 * i
            der = 2 * i + 1
            trans[izq] = dist[der] * ft_der[i]
            trans[der] = dist[izq] * ft_izq[i]

        for idx in range(num_ext):
            acumulados[idx] += dist[idx] + trans[idx]

        historial_ciclos.append({
            "ciclo": c,
            "distribucion": dist,
            "transporte": trans,
        })

    equilibrio_nudos = []
    for k in range(n + 1):
        if apoyos_activos[k] == "Empotrado":
            residual = 0.0
            suma_m = sum(acumulados[idx] for idx in extremos_en_nudo(k))
        else:
            suma_m = sum(acumulados[idx] for idx in extremos_en_nudo(k))
            residual = abs(suma_m)
        equilibrio_nudos.append({
            "Nudo": nodos[k],
            "Σ M Final": round(suma_m, 4),
            "Residual": residual,
        })

    residual_max = max(x["Residual"] for x in equilibrio_nudos)
    max_fd_err = max(x["Error FD"] for x in verif_fd_nudos)

    if any(ap == "Libre" for ap in apoyos_activos):
        estado = "REVISAR LIBRES"
    elif max_fd_err > 1e-6:
        estado = "REVISAR FD"
    elif residual_max < 0.001:
        estado = "EQUILIBRADO"
    else:
        estado = "MAS CICLOS"

    return {
        "nodos": nodos,
        "apoyos": apoyos_activos,
        "ext_labels": ext_labels,
        "tramos": tramos_calc,
        "fd": fd,
        "mep_inicial": mep_inicial,
        "ciclos": historial_ciclos,
        "momentos_finales": acumulados,
        "verif_fd_nudos": verif_fd_nudos,
        "equilibrio_nudos": equilibrio_nudos,
        "residual_max": residual_max,
        "estado": estado,
    }