# ANSYS Mechanical 2022 R2
# Paste into the Mechanical scripting console (Automation > Scripting).
# Creates: CSYS at probe point -> construction surface -> von Mises stress on that surface.
# Body selection is left empty so the user picks bodies in the GUI.

from Ansys.Mechanical.DataModel.Enums import (
    CoordinateSystemAxisType,
    CoordinateSystemAlignmentType,
    GeometryDefineByType,
)

# ---- inputs ----
origin = [-3412.000000, 1563.250000,	425.000000]   # x, y, z from probe (in length_unit)
normal_axis = "X"          # "X", "Y", or "Z" - global direction of surface normal
length_unit = "mm"
analysis_index = 0         # which analysis to add the stress result to (0-based)
# ----------------

prefix = "ProbeStress"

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

# pick the smallest unused index across CS / surface / stress so a new run gets a fresh number
cg = model.ConstructionGeometry
if cg is None:
    cg = model.AddConstructionGeometry()
solution = model.Analyses[analysis_index].Solution
idx = max(
    next_index(model.CoordinateSystems.Children, "CS_" + prefix),
    next_index(cg.Children, "Surface_" + prefix),
    next_index(solution.Children, "Stress_" + prefix),
)
tag = "{}_{:02d}_n{}".format(prefix, idx, normal_axis.upper())

# 1) coordinate system at probe point, primary (Z) axis aligned with chosen global axis
cs = model.CoordinateSystems.AddCoordinateSystem()
cs.Name = "CS_" + tag
cs.OriginX = Quantity(origin[0], length_unit)
cs.OriginY = Quantity(origin[1], length_unit)
cs.OriginZ = Quantity(origin[2], length_unit)
cs.PrimaryAxis = CoordinateSystemAxisType.PositiveZAxis
cs.PrimaryAxisDefineBy = {
    "X": CoordinateSystemAlignmentType.GlobalX,
    "Y": CoordinateSystemAlignmentType.GlobalY,
    "Z": CoordinateSystemAlignmentType.GlobalZ,
}[normal_axis.upper()]

# 2) construction surface (XY-plane of cs; normal = cs Z-axis)
surf = cg.AddSurface()
surf.CoordinateSystem = cs
surf.Name = "Surface_" + tag

# 3) von Mises stress scoped to the surface (bodies left to user selection)
eqv = solution.AddEquivalentStress()
eqv.Name = "Stress_" + tag
eqv.ScopingMethod = GeometryDefineByType.Surface
eqv.Surface = surf
