#!/usr/bin/env python3
"""Generate all publication plots for the injector CFD/FEA study."""

import json
import math
import struct
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "analysis/figures"
RUNS = ROOT / "analysis/cfd/runs"
FEA_RUNS = ROOT / "analysis/fea/runs"
FEA_MESH = ROOT / "analysis/fea/meshes"
FIG.mkdir(parents=True, exist_ok=True)

U_SCALE = 5.6 / 0.02


def load_summary(variant, target):
    p = RUNS / f"prod_{variant}_128_dp{target}" / "summary.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def load_all_summaries():
    out = {}
    for v in [
        "unbaffled_baseline",
        "baffled_baseline",
        "unbaffled_thick_plate",
        "baffled_thick_plate",
    ]:
        for t in [200, 500, 1000, 1500]:
            s = load_summary(v, t)
            if s:
                out[(v, t)] = s
    return out


def fig1_maldistribution(summaries):
    fig, ax = plt.subplots(figsize=(8.5, 5.2), dpi=300)
    colors = {
        "unbaffled_baseline": "#d62728",
        "baffled_baseline": "#1f77b4",
        "unbaffled_thick_plate": "#ff7f0e",
        "baffled_thick_plate": "#2ca02c",
    }
    labels = {
        "unbaffled_baseline": "Unbaffled baseline",
        "baffled_baseline": "Baffled baseline",
        "unbaffled_thick_plate": "Unbaffled thick plate",
        "baffled_thick_plate": "Baffled thick plate",
    }
    any_data = False
    for v in [
        "unbaffled_baseline",
        "baffled_baseline",
        "unbaffled_thick_plate",
        "baffled_thick_plate",
    ]:
        s = summaries.get((v, 1000))
        if not s:
            continue
        any_data = True
        pf = s["maldistribution"]["port_flows"]
        r = np.array([math.hypot(p["x_mm"], p["y_mm"]) for p in pf])
        m = np.array([p["m_dot_kg_s"] for p in pf])
        y = m / m.mean()
        rng = np.random.default_rng(1)
        ax.scatter(
            r + rng.uniform(-0.8, 0.8, len(r)),
            y,
            color=colors[v],
            alpha=0.55,
            s=26,
            edgecolors="none",
            label=f"{labels[v]} (RMS {s['maldistribution']['rms_pct']:.2f}%)",
        )
        # ring mean line/markers
        rr = [0.0, 20.0, 36.0, 50.0]
        means = []
        for rn in ["Center", "Ring 1", "Ring 2", "Ring 3"]:
            means.append(s["maldistribution"]["ring_stats"][rn]["norm_pct"] / 100.0)
        ax.plot(rr, means, color=colors[v], lw=1.8, marker="o", ms=5)
    if not any_data:
        print("fig1 skipped, no CFD summaries yet")
        plt.close(fig)
        return
    ax.axhline(1.0, color="black", lw=1.0, ls="--")
    ax.axhspan(0.98, 1.02, color="green", alpha=0.10, label="+/-2% band")
    ax.axhspan(0.97, 1.03, color="green", alpha=0.05, label="+/-3% band")
    ax.set_xlabel("Orifice radial position R (mm)")
    ax.set_ylabel(r"Normalized orifice mass flow $\dot{m}_i / \bar{\dot{m}}$")
    ax.set_title(
        "Orifice Flow Maldistribution Radial Profile (nominal 1.0 MPa total delta-P)",
        fontweight="bold",
    )
    ax.set_xticks([0, 20, 36, 50])
    ax.set_xlim(-4, 56)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8, loc="best")
    fig.tight_layout()
    fig.savefig(FIG / "fig1_orifice_maldistribution.png", dpi=300)
    plt.close(fig)
    print("wrote fig1")


def fig2_flow_bench(summaries):
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300)
    configs = [
        ("baffled_baseline", "#1f77b4", "-", "Baffled baseline (L/D=5.0, D=2.8 mm)"),
        (
            "baffled_thick_plate",
            "#2ca02c",
            "-",
            "Baffled thick plate (L/D=5.625, D=3.2 mm)",
        ),
        ("unbaffled_baseline", "#d62728", "--", "Unbaffled baseline"),
        ("unbaffled_thick_plate", "#ff7f0e", "--", "Unbaffled thick plate"),
    ]
    any_data = False
    for v, c, ls, lab in configs:
        pts = sorted([(t, summaries[(v, t)]) for (vv, t) in summaries if vv == v])
        if not pts:
            continue
        any_data = True
        dp = np.array([s["dp_total_mpa"] for _, s in pts])
        mdot = np.array([s["mass_flow_in_kg_s"] for _, s in pts])
        re = np.array([s["reynolds_orifice"] for _, s in pts])
        cd = np.array([s["cd_overall"] for _, s in pts])
        cdo = np.array([s["cd_orifice"] for _, s in pts])
        axes[0].plot(
            np.sqrt(dp), mdot, ls=ls, color=c, marker="o", ms=4, label=lab, lw=1.6
        )
        axes[1].plot(
            re, cd, ls=ls, color=c, marker="o", ms=4, label=lab + " overall", lw=1.6
        )
        axes[1].plot(re, cdo, ls=":", color=c, marker="s", ms=3, lw=1.0, alpha=0.8)
    if not any_data:
        print("fig2 skipped, no CFD summaries yet")
        plt.close(fig)
        return
    axes[0].set_xlabel(r"$\sqrt{\Delta P}\ \mathrm{(MPa^{0.5})}$")
    axes[0].set_ylabel("Mass flow rate (kg/s)")
    axes[0].set_title("Flow-bench curve", fontweight="bold")
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=7)
    axes[1].axhspan(
        0.61, 0.65, color="gray", alpha=0.15, label="classic short/orifice Cd 0.61-0.65"
    )
    axes[1].axhspan(
        0.78,
        0.82,
        color="purple",
        alpha=0.10,
        label="classic reattached L/D~5.6 Cd 0.78-0.82",
    )
    axes[1].set_xlabel("Orifice Reynolds number")
    axes[1].set_ylabel("Discharge coefficient Cd")
    axes[1].set_title(
        "Cd vs orifice Re (solid: overall, dotted: orifice-only)", fontweight="bold"
    )
    axes[1].grid(alpha=0.25)
    axes[1].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_flow_bench_curve.png", dpi=300)
    plt.close(fig)
    print("wrote fig2")


def fig3_loss_breakdown(summaries):
    variants = [
        "unbaffled_baseline",
        "baffled_baseline",
        "unbaffled_thick_plate",
        "baffled_thick_plate",
    ]
    data = []
    labels = []
    for v in variants:
        s = summaries.get((v, 1000))
        if not s:
            continue
        data.append(s["loss_breakdown"])
        labels.append(v.replace("_", "\n"))
    if not data:
        print("fig3 skipped, no CFD summaries yet")
        return
    inlet = np.array([d["inlet_dome_pct"] for d in data])
    baffle = np.array([d["baffle_pct"] for d in data])
    orif = np.array([d["orifices_pct"] for d in data])
    x = np.arange(len(data))
    fig, ax = plt.subplots(figsize=(8.5, 5.0), dpi=300)
    ax.bar(x, inlet, label="Inlet + dome", color="#4c72b0")
    ax.bar(x, baffle, bottom=inlet, label="Baffle plate", color="#dd8452")
    ax.bar(x, orif, bottom=inlet + baffle, label="49 orifices", color="#55a868")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Share of total pressure drop (%)")
    ax.set_ylim(0, 105)
    ax.set_title(
        "Pressure Loss Breakdown at Nominal 1.0 MPa Total Delta-P", fontweight="bold"
    )
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    for i in range(len(data)):
        if inlet[i] > 5:
            ax.text(
                i,
                inlet[i] / 2,
                f"{inlet[i]:.0f}%",
                ha="center",
                va="center",
                color="white",
                fontsize=7,
            )
        if baffle[i] > 5:
            ax.text(
                i,
                inlet[i] + baffle[i] / 2,
                f"{baffle[i]:.0f}%",
                ha="center",
                va="center",
                color="white",
                fontsize=7,
            )
        ax.text(
            i,
            inlet[i] + baffle[i] + orif[i] / 2,
            f"{orif[i]:.0f}%",
            ha="center",
            va="center",
            color="white",
            fontsize=7,
        )
    fig.tight_layout()
    fig.savefig(FIG / "fig3_pressure_loss_breakdown.png", dpi=300)
    plt.close(fig)
    print("wrote fig3")


def get_fe(v, lc):
    p = FEA_RUNS / f"{v}_{lc}" / "metrics.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def min_sf_fe(m):
    if not m:
        return None
    vals = []
    g = m["global"]
    for key in ["peak_overall"]:
        if g.get(key):
            vals.append(g[key]["safety_factor"])
    l = m.get("local_groove", {})
    for key in ["peak_upper_gland_fillet", "peak_lower_gland_fillet"]:
        if l.get(key):
            vals.append(l[key]["safety_factor"])
    return min(vals) if vals else None


def fig4_structural():
    variants = ["baseline", "thick_plate"]
    loads = ["operating", "proof"]
    labels = ["Baseline\n(14 mm, D 2.8 mm)", "Thick plate\n(18 mm, D 3.2 mm)"]
    colors = {"operating": "#4c72b0", "proof": "#c44e52"}
    defl = {lc: [] for lc in loads}
    sf = {lc: [] for lc in loads}
    for lc in loads:
        for v in variants:
            m = get_fe(v, lc)
            defl[lc].append(
                abs(m["global"]["center_deflection"]["mid_surface_center_uz_mm"])
                if m
                else 0.0
            )
            sf[lc].append(min_sf_fe(m) if m else 0.0)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), dpi=300)
    x = np.arange(2)
    w = 0.35
    for i, lc in enumerate(loads):
        axes[0].bar(
            x + (i - 0.5) * w,
            defl[lc],
            width=w,
            color=colors[lc],
            label=f"{lc.title()}",
        )
        axes[1].bar(
            x + (i - 0.5) * w, sf[lc], width=w, color=colors[lc], label=f"{lc.title()}"
        )
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels)
    axes[0].set_ylabel("Faceplate center axial deflection (mm)")
    axes[0].set_title("Faceplate Center Deflection", fontweight="bold")
    axes[0].grid(axis="y", alpha=0.25)
    axes[0].legend(fontsize=8)
    for i, lc in enumerate(loads):
        for j, val in enumerate(defl[lc]):
            axes[0].text(
                j + (i - 0.5) * w,
                val,
                f"{val:.3f}",
                ha="center",
                va="bottom",
                fontsize=7,
            )
    axes[1].axhline(1.0, color="black", ls="--", lw=1, label="SF = 1")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels)
    axes[1].set_ylabel("Minimum yield safety factor (Sy=205 MPa)")
    axes[1].set_title(
        "Minimum Safety Factor (incl. R0.4 gland fillets)", fontweight="bold"
    )
    axes[1].grid(axis="y", alpha=0.25)
    axes[1].legend(fontsize=8)
    for i, lc in enumerate(loads):
        for j, val in enumerate(sf[lc]):
            axes[1].text(
                j + (i - 0.5) * w,
                val,
                f"{val:.2f}",
                ha="center",
                va="bottom",
                fontsize=7,
            )
    fig.tight_layout()
    fig.savefig(FIG / "fig4_structural_comparison.png", dpi=300)
    plt.close(fig)
    print("wrote fig4")


def read_snapshot(path):
    with open(path, "rb") as f:
        magic = f.read(4)
        nx, ny, nz = struct.unpack("<3I", f.read(12))
        step = struct.unpack("<Q", f.read(8))[0]
        n = nx * ny * nz
        u = np.fromfile(f, dtype="<f4", count=n).reshape((nz, ny, nx))
        v = np.fromfile(f, dtype="<f4", count=n).reshape((nz, ny, nx))
        w = np.fromfile(f, dtype="<f4", count=n).reshape((nz, ny, nx))
        speed = np.fromfile(f, dtype="<f4", count=n).reshape((nz, ny, nx))
        rho = np.fromfile(f, dtype="<f4", count=n).reshape((nz, ny, nx))
        pressure = np.fromfile(f, dtype="<f4", count=n).reshape((nz, ny, nx))
        solid = np.fromfile(f, dtype=np.uint8, count=n).reshape((nz, ny, nx))
    return {
        "nx": nx,
        "ny": ny,
        "nz": nz,
        "u": u,
        "v": v,
        "w": w,
        "speed": speed,
        "pressure": pressure,
        "solid": solid,
    }


def fig5a_cfd_midplane(summaries):
    pairs = [
        ("unbaffled_baseline", "Unbaffled baseline"),
        ("baffled_baseline", "Baffled baseline"),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 11.2), dpi=260, sharex=True)
    any_data = False
    for ax, (v, label) in zip(axes, pairs):
        rd = RUNS / f"prod_{v}_128_dp1000"
        snap_path = rd / "snapshot_3d.bin"
        if not snap_path.exists():
            ax.text(0.5, 0.5, f"missing {v}", ha="center", transform=ax.transAxes)
            continue
        any_data = True
        top_z = 0.102 if "baseline" in v else 0.106
        lx = top_z + 0.025
        snap = read_snapshot(snap_path)
        nx, ny, nz = snap["nx"], snap["ny"], snap["nz"]
        dx, dy, dz = lx / nx, 0.124 / ny, 0.124 / nz
        jy = ny // 2
        spd = snap["speed"][:, jy, :].astype(np.float64) * U_SCALE
        us = snap["u"][:, jy, :].astype(np.float64) * U_SCALE
        ws = snap["w"][:, jy, :].astype(np.float64) * U_SCALE
        solid = snap["solid"][:, jy, :] != 0
        xs_s = (np.arange(nx) + 0.5) * dx
        zs_s = (np.arange(nz) + 0.5) * dz
        ix_rev = np.arange(nx)[::-1]
        zcad = top_z - xs_s[ix_rev]  # increasing upward
        xcad = zs_s - 0.062
        spd2 = spd[:, ix_rev].T
        solid2 = solid[:, ix_rev].T
        ux2 = ws[:, ix_rev].T
        uz2 = -us[:, ix_rev].T
        spd_masked = np.ma.masked_where(solid2, spd2)
        cmap = plt.get_cmap("jet").copy()
        cmap.set_bad(color="#22252a")
        im = ax.imshow(
            spd_masked,
            origin="lower",
            aspect="equal",
            extent=[xcad[0] * 1e3, xcad[-1] * 1e3, zcad[0] * 1e3, zcad[-1] * 1e3],
            cmap=cmap,
            vmin=0,
            vmax=max(np.percentile(spd2[~solid2], 98.5), 1.0),
        )
        # streamlines on a lightly downsampled grid
        step = 4
        X = xcad[::step] * 1e3
        Z = zcad[::step] * 1e3
        UX = ux2[::step, ::step]
        UZ = uz2[::step, ::step]
        ax.streamplot(
            X,
            Z,
            UX,
            UZ,
            density=[1.0, 1.1],
            color="white",
            linewidth=0.55,
            arrowsize=0.6,
        )
        ax.set_title(
            f"{label}: XZ mid-plane speed and streamlines (nominal 1.0 MPa)",
            fontweight="bold",
            fontsize=10,
        )
        ax.set_ylabel("CAD Z (mm)")
        fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02, label="|U| (m/s)")
    axes[-1].set_xlabel("CAD X (mm)")
    if not any_data:
        print("fig5a skipped")
        plt.close(fig)
        return
    fig.tight_layout()
    fig.savefig(FIG / "fig5a_cfd_midplane_streamlines.png", dpi=260)
    plt.close(fig)
    print("wrote fig5a")


def fig5b_orifice_map(summaries):
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.8), dpi=280)
    confs = [("unbaffled_baseline", "Unbaffled baseline"), ("baffled_baseline", "Baffled baseline"),
             ("baffled_thick_plate", "Baffled thick plate")]
    any_data = False
    vals = {}
    for v, _ in confs:
        s = summaries.get((v, 1000))
        if s:
            vals[v] = np.array([p["v_exit_m_s"] for p in s["maldistribution"]["port_flows"]])
    shared_vmin = min((vals[v].min() for v in ["unbaffled_baseline", "baffled_baseline"] if v in vals), default=0.0)
    shared_vmax = max((vals[v].max() for v in ["unbaffled_baseline", "baffled_baseline"] if v in vals), default=1.0)
    markers = None
    for i, (ax, (v, label)) in enumerate(zip(axes, confs)):
        s = summaries.get((v, 1000))
        if not s:
            ax.set_title(f"{label} (missing)")
            continue
        any_data = True
        pf = s["maldistribution"]["port_flows"]
        x = np.array([p["x_mm"] for p in pf])
        y = np.array([p["y_mm"] for p in pf])
        vel = np.array([p["v_exit_m_s"] for p in pf])
        if i < 2:
            vmin, vmax = shared_vmin, shared_vmax
        else:
            vmin, vmax = vel.min(), vel.max()
        sc = ax.scatter(x, y, c=vel, s=125, cmap="viridis", vmin=vmin, vmax=vmax,
                        edgecolors="black", linewidth=0.35)
        ax.set_aspect("equal")
        ax.set_xlim(-58, 58); ax.set_ylim(-58, 58)
        ax.set_title(f"{label}\nRMS {s['maldistribution']['rms_pct']:.2f}%, max {s['maldistribution']['max_pct']:.2f}%",
                     fontsize=9, fontweight="bold")
        ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")
        if i == 1:
            fig.colorbar(sc, ax=[axes[0], axes[1]], fraction=0.036, pad=0.02,
                         label="Orifice exit velocity (m/s, shared scale)")
        elif i == 2:
            fig.colorbar(sc, ax=ax, fraction=0.046, pad=0.02,
                         label="Orifice exit velocity (m/s, thick-plate scale)")
    if not any_data:
        print("fig5b skipped")
        plt.close(fig)
        return
    fig.tight_layout()
    fig.savefig(FIG / "fig5b_orifice_exit_velocity_map.png", dpi=280)
    plt.close(fig)
    print("wrote fig5b")

def nodal_average_stress(nodes, tets, stress):
    vm = stress[:, 0]
    body = tets[:, 10]
    acc = np.zeros(len(nodes))
    cnt = np.zeros(len(nodes))
    for e in range(len(tets)):
        if body[e] != 3:
            continue
        for n in tets[e, :4]:
            acc[n] += vm[e]
            cnt[n] += 1
    out = np.zeros(len(nodes))
    mask = cnt > 0
    out[mask] = acc[mask] / cnt[mask]
    return out


def fig5c_faceplate_contours():
    from matplotlib.tri import LinearTriInterpolator
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 9.8), dpi=260)
    for row, v in enumerate(["baseline", "thick_plate"]):
        mesh = FEA_MESH / v
        run = FEA_RUNS / f"{v}_proof"
        if not (run / "u.bin").exists():
            continue
        nodes = np.loadtxt(mesh / "nodes.txt")
        tets = np.loadtxt(mesh / "tets.txt", dtype=np.int64)
        faces = np.loadtxt(mesh / "faces.txt", dtype=np.int64)
        u = np.fromfile(run / "u.bin", dtype=np.float64).reshape(-1, 3)
        stress = np.fromfile(run / "stress.bin", dtype=np.float64).reshape(-1, 7)
        nstress = nodal_average_stress(nodes, tets, stress)
        sel = []
        for f in faces:
            if f[7] != 3:
                continue
            pts = nodes[f[:3]]
            c = pts.mean(axis=0)
            if abs(c[2]) < 0.0005 and math.hypot(c[0], c[1]) < 0.0600:
                sel.append(f[:3])
        tris = np.array(sel)
        used = np.unique(tris)
        remap = {int(n): i for i, n in enumerate(used)}
        tri_idx = np.vectorize(lambda n: remap[int(n)])(tris)
        xy = nodes[used, :2] * 1e3
        from scipy.interpolate import griddata
        gx = np.linspace(-60, 60, 361); gy = np.linspace(-60, 60, 361)
        GX, GY = np.meshgrid(gx, gy)
        mask = np.hypot(GX, GY) > 60.0
        # mask the 49 circular orifice holes explicitly
        D = 2.8 if v == "baseline" else 3.2
        orif = [(0.0, 0.0)]
        for rr, n in ((20.0, 8), (36.0, 16), (50.0, 24)):
            for k in range(n):
                a = 2.0 * math.pi * k / n
                orif.append((rr * math.cos(a), rr * math.sin(a)))
        for ox, oy in orif:
            mask |= (np.hypot(GX - ox, GY - oy) <= D * 0.5)
        uz = u[used, 2] * 1e3
        sv = nstress[used] / 1e6
        UZ = np.ma.masked_where(mask, griddata(xy, uz, (GX, GY), method="linear"))
        SV = np.ma.masked_where(mask, griddata(xy, sv, (GX, GY), method="linear"))
        ax = axes[row, 0]
        tp = ax.pcolormesh(GX, GY, UZ, shading="auto", cmap="turbo")
        ax.set_aspect("equal"); ax.set_xlim(-62, 62); ax.set_ylim(-62, 62)
        ax.set_title(f"{v.replace('_', ' ').title()} proof: faceplate Z=0 bottom face\naxial deflection uz (mm)", fontsize=8.0, fontweight="bold")
        fig.colorbar(tp, ax=ax, fraction=0.046, pad=0.02)
        ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")
        ax = axes[row, 1]
        tp2 = ax.pcolormesh(GX, GY, SV, shading="auto", cmap="magma")
        ax.set_aspect("equal"); ax.set_xlim(-62, 62); ax.set_ylim(-62, 62)
        elem_peak = 139.7 if v == "baseline" else 76.8
        ax.set_title(f"{v.replace('_', ' ').title()} proof: faceplate Z=0 bottom face\nnodal-avg von Mises (MPa); element peak {elem_peak:.1f} MPa (Table 4.1)", fontsize=7.6, fontweight="bold")
        fig.colorbar(tp2, ax=ax, fraction=0.046, pad=0.02)
        ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")
    fig.tight_layout()
    fig.savefig(FIG / "fig5c_faceplate_deflection_stress.png", dpi=260)
    plt.close(fig)
    print("wrote fig5c")

def main():
    summaries = load_all_summaries()
    fig1_maldistribution(summaries)
    fig2_flow_bench(summaries)
    fig3_loss_breakdown(summaries)
    fig4_structural()
    fig5a_cfd_midplane(summaries)
    fig5b_orifice_map(summaries)
    fig5c_faceplate_contours()


if __name__ == "__main__":
    main()
