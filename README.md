# Tilt and gyroscope bias estimation

**Sensor fusion** · Python · Numerical simulation

## Can a tilt estimator recognize a misleading acceleration measurement?

RMS error was 0.16 degrees with gating, 2.93 without it and 9.35 for gyro integration. The estimated final bias was 0.809 deg/s. The gate rejected 100 updates.

![Tilt and gyroscope bias estimation simulation results](results/plot.svg)

[Plot data](results/samples.csv) · [Implementation](lab.py) · [3 automated tests](test_lab.py)

## How the experiment works

Integrate angular rate at 100 Hz and estimate a slowly varying gyro bias. The synthetic accelerometer angle jumps by 22 degrees from 8 to 9 seconds. Compare plain integration with two Kalman filters. One skips innovations beyond four predicted standard deviations. Both use the Joseph covariance update.

## Reproduce the result

Use Python 3.11 or 3.12 in a virtual environment. From the repository root, run the following commands.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python lab.py
```

The driver writes the plot, CSV and summary to `results/`. Each run replaces the preceding outputs. To restore the figure above, run `python lab.py` with no arguments.

## Change one parameter

Increase the bias and compare the final estimate with the injected value.

```sh
python lab.py --bias 2.5
```

**Comparison run**  
RMS error was 0.18 degrees with gating, 2.93 without it and 28.99 for gyro integration. The estimated final bias was 2.509 deg/s. The gate rejected 100 updates.

## Design question

**Why track bias as a state?**  
A small uncorrected rate offset integrates into a growing angle error. The angle measurements provide a reference that makes the offset observable.

## Limits

This is a single-axis angle model with known noise levels, no wrapping and synthetic acceleration artifacts. Long or gradual accelerations may pass the gate.

---

[Browse the ECE collection](https://github.com/Suryagnik414#ece-lab-collection) · [Suryagnik Roy](https://suryagnik414.github.io/)
