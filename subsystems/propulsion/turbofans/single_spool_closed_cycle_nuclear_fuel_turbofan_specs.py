from dataclasses import dataclass
from subsystems.propulsion.shared_components.inlets.subsonic_inlet_specs import SubsonicInletSpecs
from subsystems.propulsion.shared_components.inlets.subsonic_inlet_geometry import SubsonicInletGeometry
from subsystems.propulsion.turbofans.components.fan.fan_specs import FanSpecs
from subsystems.propulsion.shared_components.compressors.axial_compressor_specs import AxialCompressorSpecs
from subsystems.propulsion.shared_components.compressors.axial_compressor_geometry import AxialCompressorGeometry
from subsystems.propulsion.shared_components.combustors.combustor_specs import CombustorSpecs
from subsystems.propulsion.shared_components.heat_exchangers.heat_exchanger_specs import HeatExchangerSpecs
from subsystems.propulsion.shared_components.turbines.axial_turbine_specs import AxialTurbineSpecs
from subsystems.propulsion.shared_components.nozzles.convergent_nozzle.convergent_nozzle_specs import ConvergentNozzleSpecs
from subsystems.propulsion.turbofans.components.duct.duct_specs import DuctSpecs


@dataclass
class SingleSpoolClosedCycleNuclearTurbofanSpecs:
    """
    No defaults: values come from a vehicle specification (e.g. systems/missiles/SSC_X_9_SKYFALL/specifications/engine.py).
    """
    bypass_ratio: float                     # [-]
    subsonic_inlet: SubsonicInletSpecs
    subsonic_inlet_geometry: SubsonicInletGeometry
    fan: FanSpecs
    compressor: AxialCompressorSpecs
    compressor_geometry: AxialCompressorGeometry
    combustor: CombustorSpecs
    hx: HeatExchangerSpecs
    turbine: AxialTurbineSpecs
    core_nozzle: ConvergentNozzleSpecs
    bypass_duct: DuctSpecs
    bypass_nozzle: ConvergentNozzleSpecs
