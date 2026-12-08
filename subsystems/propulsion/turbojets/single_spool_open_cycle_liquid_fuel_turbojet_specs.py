from dataclasses import dataclass
from subsystems.propulsion.shared_components.inlets.subsonic_inlet_specs import SubsonicInletSpecs
from subsystems.propulsion.shared_components.inlets.subsonic_inlet_geometry import SubsonicInletGeometry
from subsystems.propulsion.shared_components.compressors.axial_compressor_specs import AxialCompressorSpecs
from subsystems.propulsion.shared_components.compressors.axial_compressor_geometry import AxialCompressorGeometry
from subsystems.propulsion.shared_components.combustors.combustor_specs import CombustorSpecs
from subsystems.propulsion.shared_components.turbines.axial_turbine_specs import AxialTurbineSpecs
from subsystems.propulsion.shared_components.nozzles.convergent_nozzle.convergent_nozzle_specs import ConvergentNozzleSpecs


@dataclass
class SingleSpoolOpenCycleLiquidFuelTurbojetSpecs:
    """
    No defaults: values come from a vehicle specification (e.g. systems/missiles/SSC_X_9_SKYFALL/specifications/engine.py).
    """
    subsonic_inlet: SubsonicInletSpecs
    subsonic_inlet_geometry: SubsonicInletGeometry
    compressor: AxialCompressorSpecs
    compressor_geometry: AxialCompressorGeometry
    combustor: CombustorSpecs
    turbine: AxialTurbineSpecs
    nozzle: ConvergentNozzleSpecs
