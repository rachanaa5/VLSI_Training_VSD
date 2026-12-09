from pathlib import Path
import re, subprocess, csv

root = Path("assessment/GLS_STA")
libroot = Path.home() / "open-pdks/sky130/sky130A/libs.ref/sky130_fd_sc_hd/lib"
base_tcl = (root / "reports/focus_corner.tcl").read_text()

corners = [
    "tt_025C_1v80",
    "ff_100C_1v65",
    "ff_100C_1v95",
    "ff_n40C_1v56",
    "ff_n40C_1v65",
    "ff_n40C_1v76",
    "ss_100C_1v40",
    "ss_100C_1v60",
    "ss_n40C_1v28",
    "ss_n40C_1v35",
    "ss_n40C_1v40",
    "ss_n40C_1v44",
    "ss_n40C_1v76",
]

outdir = root / "reports/multicorner"
rows = []

for scenario, sdc in [
    ("reference", root / "sdc/reference.sdc"),
    ("modified", root / "sdc/modified.sdc"),
]:
    for corner in corners:
        tcl = base_tcl
        tcl = re.sub(
            r"(?m)^read_liberty .*sky130_fd_sc_hd__.*\.lib.*$",
            f"read_liberty {libroot}/sky130_fd_sc_hd__{corner}.lib",
            tcl
        )
        tcl = re.sub(
            r"(?m)^read_sdc .*?$",
            f"read_sdc {sdc}",
            tcl
        )

        script = outdir / f"{scenario}_{corner}.tcl"
        log = outdir / f"{scenario}_{corner}.log"
        script.write_text(tcl)

        print(f"RUN {scenario:9s} {corner}", flush=True)
        result = subprocess.run(
            ["sta", "-exit", str(script)],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )
        log.write_text(result.stdout)

        slacks = re.findall(
            r"([-+]?\d+(?:\.\d+)?)\s+slack\s+\((VIOLATED|MET)\)",
            result.stdout
        )
        setup = float(slacks[0][0]) if len(slacks) > 0 else None
        hold = float(slacks[1][0]) if len(slacks) > 1 else None

        wns = re.findall(r"(?m)^wns\s+(\S+)", result.stdout)
        tns = re.findall(r"(?m)^tns\s+(\S+)", result.stdout)

        rows.append({
            "corner": corner,
            "scenario": scenario,
            "setup_path_slack_ns": setup,
            "hold_path_slack_ns": hold,
            "reported_wns": wns[-1] if wns else "NOT_REPORTED",
            "reported_tns": tns[-1] if tns else "NOT_REPORTED",
            "exit_code": result.returncode,
        })

csvfile = root / "reports/multicorner_results.csv"
with csvfile.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("\nCSV:", csvfile)
print("Completed jobs:", len(rows))
print("Nonzero STA exits:", sum(r["exit_code"] != 0 for r in rows))
for r in rows:
    print(r["scenario"], r["corner"],
          "setup=", r["setup_path_slack_ns"],
          "hold=", r["hold_path_slack_ns"],
          "WNS=", r["reported_wns"],
          "TNS=", r["reported_tns"])
