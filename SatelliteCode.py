# ================================================================
# SatelliteCode_Perfect.py
# Continuity Theory – Translation Simultaneity Simulation
# Author: Jörg Geisbauer (Team Earth)
# ORCID: 0000-0001-9160-6427
# ================================================================
# Dieses Modul simuliert den Zeitverlauf zweier Satellitenbahnen und
# vergleicht ihre Eigenzeiten (τ) mit der Koordinatenzeit (t),
# um Translation Simultaneity im Sinne der Continuity Theory
# zu demonstrieren.
# ================================================================

from __future__ import annotations
import numpy as np
from datetime import datetime
from dataclasses import dataclass
from typing import Tuple

# ------------------------------------------------
# Optional Skyfield dependency (für reale TLEs)
# ------------------------------------------------
try:
    from skyfield.api import load, EarthSatellite
    SKYFIELD_AVAILABLE = True
except Exception:
    SKYFIELD_AVAILABLE = False

# === Physikalische Konstanten ===
G = 6.67430e-11   # Gravitationskonstante (m³/kg/s²)
M = 5.972e24      # Erdmasse (kg)
MU = G * M        # Standard-Gravitationsparameter (µ)
C = 299_792_458.0 # Lichtgeschwindigkeit (m/s)

# ------------------------------------------------
# Hilfsstrukturen: Simple Orbit (Fallback)
# ------------------------------------------------
@dataclass
class SimpleOrbit:
    """Fallback-Orbitmodell: einfache Kreisbahn in der x-y-Ebene"""
    radius_m: float
    period_s: float
    phase: float


def _simple_pos_at(orbit: SimpleOrbit, t_s: float) -> np.ndarray:
    """Position [m] auf Kreisbahn in der x-y-Ebene"""
    theta = 2 * np.pi * ((t_s / orbit.period_s) + orbit.phase)
    return np.array([
        orbit.radius_m * np.cos(theta),
        orbit.radius_m * np.sin(theta),
        0.0
    ])


def _simple_vel_at(orbit: SimpleOrbit, t_s: float) -> np.ndarray:
    """Geschwindigkeit [m/s] auf Kreisbahn"""
    omega = 2 * np.pi / orbit.period_s
    theta = 2 * np.pi * ((t_s / orbit.period_s) + orbit.phase)
    return np.array([
        -orbit.radius_m * omega * np.sin(theta),
        +orbit.radius_m * omega * np.cos(theta),
        0.0
    ])

# ------------------------------------------------
# Positions- & Geschwindigkeitsfunktionen
# ------------------------------------------------
def position_at(sat, ts, start_dt: datetime, t_s: float) -> np.ndarray:
    """Gibt Position [3] in m zum Zeitpunkt (start_dt + t_s) zurück."""
    if SKYFIELD_AVAILABLE and hasattr(sat, "at"):
        if ts is None:
            ts = load.timescale()
        t = ts.utc(start_dt.year, start_dt.month, start_dt.day,
                   start_dt.hour, start_dt.minute, start_dt.second + t_s)
        return np.array(sat.at(t).position.km) * 1000.0
    return _simple_pos_at(sat, t_s)


def velocity_at(sat, ts, start_dt: datetime, t_s: float) -> np.ndarray:
    """Gibt Geschwindigkeit [3] in m/s zum Zeitpunkt (start_dt + t_s) zurück."""
    if SKYFIELD_AVAILABLE and hasattr(sat, "at"):
        if ts is None:
            ts = load.timescale()
        t = ts.utc(start_dt.year, start_dt.month, start_dt.day,
                   start_dt.hour, start_dt.minute, start_dt.second + t_s)
        return np.array(sat.at(t).velocity.km_per_s) * 1000.0
    return _simple_vel_at(sat, t_s)

# ------------------------------------------------
# Zeitdilatationsfaktor
# ------------------------------------------------
def rate_f(r_m: np.ndarray, v_mps: np.ndarray) -> np.ndarray:
    """Berechnet f(t) = dτ/dt ≈ 1 + U/c² - v²/(2c²) mit U = -µ/r."""
    r_norm = np.linalg.norm(r_m, axis=1)
    v_norm2 = np.sum(v_mps**2, axis=1)
    return 1.0 + (-MU / r_norm - 0.5 * v_norm2) / C**2

# ------------------------------------------------
# Integration τ(t) über Trapezregel
# ------------------------------------------------
def integrate_tau(t_seconds: np.ndarray,
                  r_m: np.ndarray,
                  v_mps: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Integriert dτ/dt → τ(t)"""
    f = rate_f(r_m, v_mps)
    dt = np.diff(t_seconds)
    d_tau = 0.5 * (f[1:] + f[:-1]) * dt
    tau = np.concatenate(([0.0], np.cumsum(d_tau)))
    return tau, f

# ------------------------------------------------
# Interpolation τ→t
# ------------------------------------------------
def invert_tau(tau_target: float, tau_arr: np.ndarray, t_arr: np.ndarray) -> float:
    """Interpoliert t(τ_target) linear"""
    if tau_target < tau_arr[0] or tau_target > tau_arr[-1]:
        raise ValueError("tau_target außerhalb des Integrationsbereichs")
    return np.interp(tau_target, tau_arr, t_arr)

# ------------------------------------------------
# Hauptsimulation
# ------------------------------------------------
def simulate_translation_simultaneity(
    sat_a,
    sat_b,
    start_dt: datetime,
    tau0: float = 7200.0,
    dt: float = 1.0,
    pad: float = 600.0,
    ts=None
):
    """Vergleicht Eigenzeit zweier Satelliten und berechnet simultane Koordinatenzeiten."""
    if SKYFIELD_AVAILABLE and ts is None and hasattr(sat_a, "at"):
        ts = load.timescale()

    seconds = np.arange(0.0, tau0 + pad + dt, dt)

    # --- Satellit A ---
    r_a = np.stack([position_at(sat_a, ts, start_dt, t) for t in seconds])
    v_a = np.stack([velocity_at(sat_a, ts, start_dt, t) for t in seconds])
    tau_a, _ = integrate_tau(seconds, r_a, v_a)
    t1 = invert_tau(tau0, tau_a, seconds)

    # --- Satellit B ---
    r_b = np.stack([position_at(sat_b, ts, start_dt, t) for t in seconds])
    v_b = np.stack([velocity_at(sat_b, ts, start_dt, t) for t in seconds])
    tau_b, _ = integrate_tau(seconds, r_b, v_b)
    t2 = invert_tau(tau0, tau_b, seconds)

    # Vergleichszeiten
    t_ref_a = float(tau0)        # naive Referenz
    t_ref_b = 0.5 * (t1 + t2)    # symmetrische Mitte

    # Abstände
    r_a0 = position_at(sat_a, ts, start_dt, t_ref_a)
    r_b0 = position_at(sat_b, ts, start_dt, t_ref_a)
    r_a_tau = position_at(sat_a, ts, start_dt, t1)
    r_b_tau = position_at(sat_b, ts, start_dt, t2)

    sep_tau = np.linalg.norm(r_a_tau - r_b_tau)
    sep_coord = np.linalg.norm(r_a0 - r_b0)

    # Ausgabe
    print("==================================================")
    print(" Continuity Theory – Translation Simultaneity ")
    print("--------------------------------------------------")
    print(f"τ₀ = {tau0:.3f} s")
    print(f"t₁ = {t1:.9f} s")
    print(f"t₂ = {t2:.9f} s")
    print(f"Δt₁−τ₀ = {(t1 - tau0)*1e6:.3f} µs")
    print(f"Δt₂−τ₀ = {(t2 - tau0)*1e6:.3f} µs")
    print(f"sep_proper_m = {sep_tau:.3f}")
    print(f"sep_coord_at_tau0_m = {sep_coord:.3f}")
    print("==================================================")

    return {
        "tau0": tau0,
        "t1_s": t1,
        "t2_s": t2,
        "sep_tau_m": sep_tau,
        "sep_coord_m": sep_coord
    }

# ------------------------------------------------
# Beispielnutzung (Offline oder mit Skyfield)
# ------------------------------------------------
if __name__ == "__main__":
    t0 = datetime(2025, 1, 1, 0, 0, 0)

    # === Beispiel: Offline-Mode mit einfachen Orbits ===
    leo = SimpleOrbit(radius_m=6.78e6, period_s=5400.0, phase=0.0)
    meo = SimpleOrbit(radius_m=2.66e7, period_s=43000.0, phase=0.3)

    simulate_translation_simultaneity(leo, meo, t0)

    # === Optional: Mit echten TLE-Daten ===
    # if SKYFIELD_AVAILABLE:
    #     ts = load.timescale()
    #     lines_iss = [
    #         "1 25544U 98067A   20344.91902778  .00002182  00000-0  44662-4 0  9993",
    #         "2 25544  51.6467  74.0149 0001236  61.3215  77.3280 15.49386336257152",
    #     ]
    #     sat_iss = EarthSatellite(*lines_iss, "ISS (ZARYA)", ts)
    #     simulate_translation_simultaneity(sat_iss, sat_iss, t0, tau0=3600.0, ts=ts)