"""Estimate tilt and gyroscope bias with a Kalman filter and reject short acceleration disturbances."""

import argparse

import numpy as np

from report import save


def fuse(gyro, accel, dt=0.01, gate=4.0):
    """State contains tilt in degrees and gyro bias in degrees per second."""
    if dt <= 0 or gate <= 0:
        raise ValueError("dt and gate must be positive")
    F = np.array([[1.0, -dt], [0.0, 1.0]])
    P = np.diag([9.0, 4.0])
    Q = np.diag([(0.25 * dt) ** 2, 0.002**2 * dt])
    R = 1.4**2
    H = np.array([1.0, 0.0])
    x = np.zeros(2)
    states = []
    accepted = []
    for rate, angle in zip(gyro, accel, strict=True):
        x = F @ x + [rate * dt, 0]
        P = F @ P @ F.T + Q
        v = angle - x[0]
        S = P[0, 0] + R
        use = abs(v) <= gate * np.sqrt(S)
        if use:
            K = P[:, 0] / S
            x += K * v
            A = np.eye(2) - np.outer(K, H)
            P = A @ P @ A.T + R * np.outer(K, K)
        states.append(x.copy())
        accepted.append(use)
    return np.array(states), np.array(accepted)


def simulate(bias=0.8):
    rng = np.random.default_rng(3)
    t = np.arange(0, 20, 0.01)
    truth = 18 * np.sin(0.9 * t) + 4 * np.sin(3 * t)
    rate = np.diff(truth, prepend=0) / 0.01 + bias + rng.normal(0, 0.25, len(t))
    z = truth + rng.normal(0, 1.4, len(t))
    z[(t >= 8) & (t < 9)] += 22
    return t, truth, rate, z


def experiment(bias=0.8):
    t, y, g, z = simulate(bias)
    a, ok = fuse(g, z)
    b, _ = fuse(g, z, gate=np.inf)
    errors = [a[:, 0] - y, b[:, 0] - y, np.cumsum(g) * 0.01 - y]
    rms = [np.sqrt(np.mean(e**2)) for e in errors]
    return (
        "Tilt error during a false acceleration cue",
        "Time (s)",
        "Angle error (degrees)",
        t[::4],
        dict(
            zip(
                ["Gated Kalman", "Ungated Kalman", "Gyro only"],
                [e[::4] for e in errors],
            )
        ),
        f"RMS error was {rms[0]:.2f} degrees with gating, {rms[1]:.2f} without it and {rms[2]:.2f} for gyro integration. The estimated final bias was {a[-1, 1]:.3f} deg/s. The gate rejected {sum(~ok)} updates.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--bias",
        type=float,
        default=0.8,
        help="Injected gyro bias in degrees per second (default: %(default)s)",
    )
    args = parser.parse_args()
    result = experiment(args.bias)
    save(*result)
