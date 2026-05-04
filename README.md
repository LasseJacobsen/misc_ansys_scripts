# misc_ansys_scripts

A small library of utility scripts for ANSYS Mechanical (Workbench, IronPython
scripting console). Drop a script into the **Automation > Scripting** editor
and run it against the active model.

Tested on ANSYS Mechanical 2022 R2.

## Scripts

### `probe_surface_stress.py`
From a probe coordinate and a global-axis surface normal, builds:

1. A coordinate system at the probe point with its Z-axis along the chosen
   global axis (X / Y / Z).
2. A construction surface on that CSYS.
3. An Equivalent (von Mises) Stress result scoped to the surface (body
   filter left empty for manual selection).

Edit the `# ---- inputs ----` block at the top of the file (origin, normal
axis, length unit, analysis index) and run. Generated objects are
auto-numbered (`CS_ProbeStress_NN_nA`, `Surface_…`, `Stress_…`) so repeated
runs don't collide.

## Usage

1. Open the model in ANSYS Mechanical.
2. **Automation > Scripting**.
3. Paste the script, edit the inputs at the top, run with `Ctrl+F5`.
