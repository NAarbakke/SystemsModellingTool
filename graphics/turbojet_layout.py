"""
Layout of the single-spool open-cycle turbojets (nuclear and liquid fuel): inlet -> core (see core_layout.py).
The inlet length is nominal - the model has no geometry for it yet.
"""
import numpy as np

from graphics.core_layout import COMBUSTOR_LENGTH, core_layout
from graphics.engine_illustration import (BODY, CASING_THICKNESS, FREESTREAM_LENGTH, EngineLayout, gas_path,
                                           inlet_profile, outer_shell)
from subsystems.propulsion.shared_components.compressors.axial_compressor_sizing import AxialCompressorSizing
from subsystems.propulsion.turbojets.single_spool_open_cycle_liquid_fuel_turbojet_specs import SingleSpoolOpenCycleLiquidFuelTurbojetSpecs
from subsystems.propulsion.turbojets.single_spool_open_cycle_nuclear_turbojet_specs import SingleSpoolOpenCycleNuclearTurbojetSpecs

INLET_LENGTH = 0.35     # [m] nominal


def turbojet_layout(specs: SingleSpoolOpenCycleNuclearTurbojetSpecs | SingleSpoolOpenCycleLiquidFuelTurbojetSpecs,
                    sizing: AxialCompressorSizing) -> EngineLayout:
    nuclear = isinstance(specs, SingleSpoolOpenCycleNuclearTurbojetSpecs)
    x_2 = INLET_LENGTH      # compressor face; the lip (station 1) is at x = 0
    L_heat = specs.reactor.fuel_rod_length if nuclear else COMBUSTOR_LENGTH
    core = core_layout(specs.compressor_geometry, sizing, L_heat, specs.nozzle, x_face=x_2)

    x, hub, wall = inlet_profile(x_2, specs.subsonic_inlet_geometry.r_lip, core.r_inner[0], core.r_outer[0])
    path = gas_path(
        ["0", "1", "2", "3", "4", "5", "9"],
        [*x, *core.x_inner], [*hub, *core.r_inner],
        [*x, *core.x_outer], [*wall, *core.r_outer])

    return EngineLayout(
        station_x={"0": -FREESTREAM_LENGTH, "1": 0.0, "2": x_2, "3": core.x_3, "4": core.x_4, "5": core.x_5, "9": core.x_9},
        gas_paths=[path],
        solids=[
            (path.x, np.zeros_like(path.x), path.r_inner, BODY),
            outer_shell(path.x, path.r_outer, CASING_THICKNESS)],
        rotors=[(x_0, x_1, path) for x_0, x_1 in core.rotors],
        stators=[(x_0, x_1, path) for x_0, x_1 in core.stators],
        rods=(*core.heat, path) if nuclear else None,
        liner=None if nuclear else (*core.heat, path),
        labels=[
            ("Inlet", 0.5 * x_2, None),
            ("Compressor", 0.5 * (x_2 + core.x_3), None),
            ("Reactor" if nuclear else "Combustor", 0.5 * (core.x_3 + core.x_4), None),
            ("Turbine", 0.5 * (core.x_4 + core.x_5), None),
            ("Nozzle", 0.5 * (core.x_5 + core.x_9), None)])
