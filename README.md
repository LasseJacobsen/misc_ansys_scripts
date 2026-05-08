# misc_ansys_scripts

A small library of utility scripts for ANSYS Mechanical (Workbench, IronPython
scripting console). Drop a script into the **Automation > Scripting** editor
and run it against the active model.

Tested on ANSYS Mechanical 2022 R2.

## Scripts

All probe scripts share the same input format — a `probe_points` dict
mapping a label to `([x, y, z], normal_axis)` — and create per-probe a
coordinate system (Z aligned with the chosen global axis) plus a
construction surface on that CSYS. They differ only in which results
they attach. Generated objects are auto-numbered so repeated runs don't
collide.

### `probe_surface_stress.py`
Adds an Equivalent (von Mises) Stress result scoped to the surface (body
filter left empty for manual selection).

### `probe_surface_principal.py`
Adds two results scoped to the surface:

1. **Pretension** — Maximum Principal Stress at the second-to-last
   timestep.
2. **UDR** — User Defined Result at the last timestep, expression
   defaults to `abs(S1_LC1+S1_LC2)/2` (edit `udr_expression`).

## Usage

1. Open the model in ANSYS Mechanical.
2. **Automation > Scripting**.
3. Paste the script, edit the inputs at the top, run with `Ctrl+F5`.
