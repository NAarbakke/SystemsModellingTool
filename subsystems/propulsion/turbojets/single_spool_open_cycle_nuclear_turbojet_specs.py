from dataclasses import dataclass
from subsystems.propulsion.shared_components.inlets.subsonic_inlet_specs import SubsonicInletSpecs
from subsystems.propulsion.shared_components.inlets.subsonic_inlet_geometry import SubsonicInletGeometry
from subsystems.propulsion.shared_components.compressors.axial_compressor_specs import AxialCompressorSpecs
from subsystems.propulsion.shared_components.compressors.axial_compressor_geometry import AxialCompressorGeometry
from subsystems.propulsion.shared_components.reactors.fast_neutron_reactor_specs import FastNeutronReactorSpecs
from subsystems.propulsion.shared_components.turbines.axial_turbine_specs import AxialTurbineSpecs
from subsystems.propulsion.shared_components.nozzles.convergent_nozzle.convergent_nozzle_specs import ConvergentNozzleSpecs


@dataclass
class SingleSpoolOpenCycleNuclearTurbojetSpecs:
    """
    No defaults: values come from a vehicle specification (e.g. systems/missiles/SSC_X_9_SKYFALL/specifications/engine.py).
    """
    subsonic_inlet: SubsonicInletSpecs
    subsonic_inlet_geometry: SubsonicInletGeometry
    compressor: AxialCompressorSpecs
    compressor_geometry: AxialCompressorGeometry
    reactor: FastNeutronReactorSpecs
    turbine: AxialTurbineSpecs
    nozzle: ConvergentNozzleSpecs
