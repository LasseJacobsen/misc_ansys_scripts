# ANSYS Mechanical 2022 R2
# Paste into the Mechanical scripting console (Automation > Scripting).
# Creates: CSYS at probe point -> construction surface -> von Mises stress on that surface.
# Body selection is left empty so the user picks bodies in the GUI.

# ExtAPI / Quantity / Model are injected by Mechanical's IronPython runtime; silence linters:
# pyright: reportUndefinedVariable=false
# pylint: disable=undefined-variable
# type: ignore

from Ansys.Mechanical.DataModel.Enums import (
    CoordinateSystemAxisType,
    CoordinateSystemAlignmentType,
    GeometryDefineByType,
)

# ---- inputs ----
# probe_points: { label: ([x, y, z], normal_axis) } where normal_axis is "X", "Y" or "Z"
probe_points = {
    "M24_stud": ([4228.000000, -702.000000, 225.000000], "X"),
    "M30_pushrod": ([-457.788155, -2360.000000, 170.719475], "Y"),
    "M30_frame": ([-3656.436323, 1958.668095, 168.025849], "X"),
    "M30_sideclamp": ([4279.527711, -1539.103466, 167.712849], "X"),
    "M30_clamp": ([-3412.000000, 1562.601499, 429.094475], "X"),
    "M42_clamp": ([-3600.460847, -2400.171650, 267.924280], "Y"),
    "M30_adapter": ([-554.125377, 2299.842116, 172.696604], "Y"),
}

length_unit = "mm"
analysis_index = 1         # which analysis to add the stress result to (0-based)
# ----------------

prefix = "ProbeStress"

axis_align = {
    "X": CoordinateSystemAlignmentType.GlobalX,
    "Y": CoordinateSystemAlignmentType.GlobalY,
    "Z": CoordinateSystemAlignmentType.GlobalZ,
}

def next_index(items, base):
    used = set()
    for it in items:
        n = it.Name
        if n.startswith(base + "_"):
            tail = n[len(base) + 1:].split("_", 1)[0]
            if tail.isdigit():
                used.add(int(tail))
    i = 1
    while i in used:
        i += 1
    return i

model = ExtAPI.DataModel.Project.Model
cg = model.ConstructionGeometry
if cg is None:
    cg = model.AddConstructionGeometry()
solution = model.Analyses[analysis_index].Solution

# starting index across CS / surface / stress so a new run gets a fresh number
idx = max(
    next_index(model.CoordinateSystems.Children, "CS_" + prefix),
    next_index(cg.Children, "Surface_" + prefix),
    next_index(solution.Children, "Stress_" + prefix),
)

for label, (origin, normal_axis) in probe_points.items():
    tag = "{}_{:02d}_{}_n{}".format(prefix, idx, label, normal_axis.upper())

    # 1) coordinate system at probe point, primary (Z) axis aligned with chosen global axis
    cs = model.CoordinateSystems.AddCoordinateSystem()
    cs.Name = "CS_" + tag
    cs.OriginX = Quantity(origin[0], length_unit)
    cs.OriginY = Quantity(origin[1], length_unit)
    cs.OriginZ = Quantity(origin[2], length_unit)
    cs.PrimaryAxis = CoordinateSystemAxisType.PositiveZAxis
    cs.PrimaryAxisDefineBy = axis_align[normal_axis.upper()]

    # 2) construction surface (XY-plane of cs; normal = cs Z-axis)
    surf = cg.AddSurface()
    surf.CoordinateSystem = cs
    surf.Name = "Surface_" + tag

    # 3) von Mises stress scoped to the surface (bodies left to user selection)
    eqv = solution.AddEquivalentStress()
    eqv.Name = "Stress_" + tag
    eqv.ScopingMethod = GeometryDefineByType.Surface
    eqv.Surface = surf

    idx += 1
