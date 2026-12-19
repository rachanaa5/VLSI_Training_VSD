# CMOS Circuit Design with Sky130 and Ngspice

A five-day hands-on workshop exploring MOSFET device behaviour, CMOS inverter
characteristics, and inverter robustness using the **SkyWater SKY130 process
design kit (PDK)** and **Ngspice**.

## Workshop overview

| Day | Focus | Main practical work |
|---|---|---|
| [Day 1](Day_1/README.md) | NMOS fundamentals and SPICE setup | Inspect Sky130 model files and simulate long-channel NMOS \(I_D\)-\(V_{DS}\) characteristics |
| [Day 2](Day_2/README.md) | Velocity saturation and inverter VTC foundations | Compare short-channel NMOS behaviour and examine \(I_D\)-\(V_{GS}\) |
| [Day 3](Day_3/README.md) | CMOS inverter switching and transient response | Plot the voltage-transfer characteristic and transient waveforms |
| [Day 4](Day_4/README.md) | Noise-margin evaluation | Extract \(V_{IL}\), \(V_{IH}\), \(V_{OL}\), \(V_{OH}\), and calculate noise margins |
| [Day 5](Day_5/README.md) | Supply and device variation | Set up repeated supply-voltage sweeps and review device-variation effects |

## Tools and technology

- **Ngspice 45.2** — circuit-level simulation
- **SkyWater SKY130 PDK** — MOSFET device models and process-corner libraries
- **Linux / WSL terminal** — repository navigation and simulation workflow

## Repository structure

```text
CMOS_Sky130/
├── README.md
├── Day_1/
│   ├── README.md
│   └── screenshots/
├── Day_2/
│   ├── README.md
│   └── screenshots/
├── Day_3/
│   ├── README.md
│   └── screenshots/
├── Day_4/
│   ├── README.md
│   └── screenshots/
└── Day_5/
    ├── README.md
    └── screenshots/
```

## Notes on results

The numerical values in the daily reports are the values recorded in the
workshop notes and simulation screenshots. They are not presented as universal
SKY130 device specifications: results depend on the selected model corner,
device dimensions, bias conditions, temperature, and simulation setup.

Some Day 5 device-variation details are described in the original workshop
notes, but a separate device-variation netlist or result screenshot was not
included in the supplied evidence set. That section is therefore kept
qualitative rather than inventing a measured result.
