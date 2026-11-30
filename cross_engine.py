def calcular_cross_fd_manual(
    num_tramos: int,
    num_ciclos: int,
    tramos: list[dict],
    fds_extremos: list[float],
) -> dict:
    n = max(1, min(8, int(num_tramos)))
    ciclos = max(1, min(10, int(num_ciclos)))

    tramos_calc = []
    for i in range(n):
        t = tramos[i]
        L = float(t.get("L", 5.0))
        E = float(t.get("E", 1.0))
        I = float(t.get("I", 1.0))
        k_calc = (E * I / L) if L > 0 else 0.0

        k_man = t.get("k_manual")
        tiene_k_man = k_man is not None and str(k_man).strip() != "" and float(k_man) != 0.0
        k_activa = float(k_man) if tiene_k_man else k_calc

        tramos_calc.append({
            "Tramo": f"T{i+1}",
            "Nudo Izq": f"N{i+1}",
            "Nudo Der": f"N{i+2}",
            "L": L,
            "E": E,
            "I": I,
            "K Calc.": k_calc,
            "K Manual": float(k_man) if tiene_k_man else None,
            "K Activa": k_activa,
            "MEP Izq (+)": float(t.get("MEP Izq (+)", 0.0)),
            "MEP Der (-)": float(t.get("MEP Der (-)", 0.0)),
        })

    # Extremos en orden: [T1-Izq, T1-Der, T2-Izq, T2-Der, ...]
    num_ext = 2 * n
    fd = [float(fds_extremos[idx]) if idx < len(fds_extremos) else 0.0 for idx in range(num_ext)]

    mep_inicial = []
    for i in range(n):
        mep_inicial.append(tramos_calc[i]["MEP Izq (+)"])
        mep_inicial.append(tramos_calc[i]["MEP Der (-)"])

    def extremos_en_nudo(nodo_idx: int) -> list[int]:
        if nodo_idx == 0:
            return [0]
        if nodo_idx == n:
            return [2 * n - 1]
        return [2 * nodo_idx - 1, 2 * nodo_idx]

    verif_fd_nudos = []
    for k in range(n + 1):
        idxs = extremos_en_nudo(k)
        suma_fd = sum(fd[idx] for idx in idxs)
        es_extremo = k in (0, n)
        ok = (abs(suma_fd - 1.0) < 1e-3) or (es_extremo and abs(suma_fd) < 1e-3)
        verif_fd_nudos.append({
            "Nudo": f"N{k+1}",
            "Suma FD": round(suma_fd, 4),
            "Estado FD": "OK" if ok else "Revisar",
        })

    historial_ciclos = []
    momentos_actuales = list(mep_inicial)
    totales = list(mep_inicial)

    for c in range(1, ciclos + 1):
        dist = [0.0] * num_ext
        for k in range(n + 1):
            idxs = extremos_en_nudo(k)
            m_nudo = sum(momentos_actuales[idx] for idx in idxs)
            for idx in idxs:
                dist[idx] = -m_nudo * fd[idx]

        trans = [0.0] * num_ext
        for i in range(n):
            izq = 2 * i
            der = 2 * i + 1
            trans[izq] = 0.5 * dist[der]
            trans[der] = 0.5 * dist[izq]

        for idx in range(num_ext):
            totales[idx] += dist[idx] + trans[idx]

        historial_ciclos.append({
            "ciclo": c,
            "distribucion": dist,
            "transporte": trans,
        })
        momentos_actuales = trans

    equilibrio_nudos = []
    for k in range(n + 1):
        idxs = extremos_en_nudo(k)
        suma_m = sum(totales[idx] for idx in idxs)
        equilibrio_nudos.append({
            "Nudo": f"N{k+1}",
            "Suma M Final": round(suma_m, 4),
        })

    return {
        "tramos": tramos_calc,
        "fd": fd,
        "verif_fd_nudos": verif_fd_nudos,
        "mep_inicial": mep_inicial,
        "ciclos": historial_ciclos,
        "momentos_finales": totales,
        "equilibrio_nudos": equilibrio_nudos,
    }