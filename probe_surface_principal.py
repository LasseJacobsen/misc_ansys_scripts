# ANSYS Mechanical 2022 R2
# Paste into the Mechanical scripting console (Automation > Scripting).
# Per probe point creates:
#   - CSYS at the probe location, Z aligned with chosen global axis
#   - Construction surface on that CSYS
#   - Maximum Principal Stress on the surface, at SECOND-TO-LAST timestep ("Pretension")
#   - User Defined Result on the surface, at LAST timestep, expression abs(S1_LC1+S1_LC2)/2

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
# probe_points: { label: ([x, y, z], normal_axis) } where normal_axis is "X", "Y", or "Z"
probe_points = {
    "M24_stud": ([3596.100000, -2393.296296, 280.000000], "Y"),
    "M30_pushrod": ([657.788155, -2360.000000, 149.280525], "Y"),
    "M30_frame": ([-3658.635026, -1851.551628, 147.131106], "X"),
    "M30_sideclamp": ([4282.969917, -1336.650000, 160.000000], "X"),
    "M30_clamp": ([-3412.000000, 1562.601499, 420.905525], "X"),
    "M42_clamp": ([3596.100000, -2393.296296, 280.000000], "Y"),
    "M30_adapter": ([-940.655694, 2291.243194, 169.534487], "Y"),
}


length_unit = "mm"
analysis_index = 1                            # which analysis to add the results to (0-based)
udr_expression = "abs(S1_LC1+S1_LC2)/2"       # User Defined Result expression
# ----------------

prefix = "S1Probe"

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
analysis = model.Analyses[analysis_index]
solution = analysis.Solution

num_steps = analysis.AnalysisSettings.NumberOfSteps
last_time = Quantity(analysis.AnalysisSettings.GetStepEndTime(num_steps).Value, "sec")
second_last_time = Quantity(analysis.AnalysisSettings.GetStepEndTime(num_steps - 1).Value, "sec")

idx = max(
    next_index(model.CoordinateSystems.Children, "CS_" + prefix),
    next_index(cg.Children, "Surface_" + prefix),
    next_index(solution.Children, "Pretension_" + prefix),
    next_index(solution.Children, "UDR_" + prefix),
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

    # 3) Pretension: Maximum Principal Stress at second-to-last timestep
    pre = solution.AddMaximumPrincipalStress()
    pre.Name = "Pretension_" + tag
    pre.ScopingMethod = GeometryDefineByType.Surface
    pre.Surface = surf
    pre.DisplayTime = second_last_time

    # 4) User Defined Result (avg of S1 across two load cases) at last timestep.
    # UDR scopes to the surface via Location (not the Surface/ScopingMethod pair used by stress results).
    udr = solution.AddUserDefinedResult()
    udr.Name = "UDR_" + tag
    udr.Expression = udr_expression
    udr.Location = surf
    udr.DisplayTime = last_time

    idx += 1
