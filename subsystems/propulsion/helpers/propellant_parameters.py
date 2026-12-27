"""
What every rocket propellant provides, solid or liquid: its ingredients and their mass fractions (read by RocketCEA).
"""
from abc import ABC, abstractmethod

from properties.propellants.propellant_reactant import PropellantReactant


class PropellantParameters(ABC):

    @property
    @abstractmethod
    def reactants(self) -> tuple[PropellantReactant, ...]:
        """The propellant's ingredients."""

    @property
    @abstractmethod
    def mass_fractions(self) -> tuple[float, ...]:
        """[-] mass fraction of each reactant, same order, summing to 1."""
