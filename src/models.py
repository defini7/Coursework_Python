"""Mathematical models for egg boiling process."""

import math
from dataclasses import dataclass
from enum import Enum


class EggSize(Enum):
    """Egg size categories."""

    SMALL = 50  # grams
    MEDIUM = 60  # grams
    LARGE = 70  # grams


@dataclass
class EggBoilingParams:
    """Parameters for egg boiling simulation."""

    cooking_time: float  # seconds
    egg_mass: float  # grams
    water_temperature: float  # Celsius
    egg_initial_temperature: float  # Celsius


class EggBoilingModel:
    """Model for egg boiling process based on realistic heat transfer physics."""

    # Heat transfer constants based on egg thermodynamics
    # Accounts for spherical heat conduction into egg yolk
    HEAT_CONDUCTIVITY = 0.5  # W/(m·K) - thermal conductivity of egg
    DENSITY = 1050  # kg/m³ - egg density (slightly heavier than water)
    SPECIFIC_HEAT = 3700  # J/(kg·K) - heat capacity similar to water
    HEAT_DIFFUSIVITY_SCALE = 3.0  # calibration factor for realistic egg heating rates


    @staticmethod
    def calculate_center_temperature(
        cooking_time: float,
        water_temp: float,
        initial_egg_temp: float,
        egg_mass: float,
    ) -> float:
        """
        Calculate temperature at the center of the egg using realistic heat diffusion.

        Implements Fourier"s law of heat conduction for spherical geometry.
        Models the temperature at the center of the egg as a function of time.

        Args:
            cooking_time: Time in seconds
            water_temp: Water temperature in Celsius
            initial_egg_temp: Initial egg temperature in Celsius
            egg_mass: Egg mass in grams

        Returns:
            Temperature at center in Celsius
        """
        if cooking_time <= 0:
            return initial_egg_temp

        # Convert mass to volume: V = m / ρ
        mass_kg = egg_mass / 1000
        volume_m3 = mass_kg / EggBoilingModel.DENSITY
        
        # For sphere: V = 4/3 * π * r³, so r = (3*V / 4π)^(1/3)
        radius = (3 * volume_m3 / (4 * math.pi)) ** (1/3)

        # Thermal diffusivity: α = k / (ρ * c)
        thermal_diffusivity = (
            EggBoilingModel.HEAT_CONDUCTIVITY /
            (EggBoilingModel.DENSITY * EggBoilingModel.SPECIFIC_HEAT)
        )
        effective_diffusivity = thermal_diffusivity * EggBoilingModel.HEAT_DIFFUSIVITY_SCALE

        # For spherical heat conduction to center:
        # Fourier number (dimensionless time): Fo = α*t / r²
        fourier_number = effective_diffusivity * cooking_time / (radius ** 2)

        # Temperature at center of sphere subjected to constant surface temperature
        # Normalized temperature: θ = (T - T_initial) / (T_water - T_initial)
        # For sphere: θ ≈ (π / 2*Fo)^0.5 * sin(π*√Fo) / √Fo for small Fo
        # Or simpler approximation: θ = 1 - exp(-π²*Fo/4) for center
        
        temp_diff = water_temp - initial_egg_temp
        
        # More accurate series solution for center temperature
        if fourier_number < 0.2:
            # Series solution for small Fourier numbers
            theta = 1 - math.exp(-fourier_number * math.pi ** 2 / 4)
        else:
            # Asymptotic solution - approaches 1 as Fo increases
            theta = 1 - (2 / math.pi) * math.exp(-fourier_number * math.pi ** 2 / 4)

        center_temp = initial_egg_temp + theta * temp_diff

        return min(center_temp, water_temp)


    @staticmethod
    def calculate_readiness_degree(center_temperature: float) -> float:
        """
        Calculate degree of egg readiness (0-100%).

        Based on real egg protein denaturation temperatures:
        - < 60°C: Raw (yolk completely liquid)
        - 60-62°C: Soft-boiled (runny yolk, set whites)
        - 62-65°C: Medium-soft (creamy yolk center, most whites set)
        - 65-70°C: Medium (mostly set yolk, pale yellow center)
        - 70-75°C: Medium-hard (mostly cooked, slightly creamy center)
        - > 75°C: Hard-boiled (completely cooked, pale yolk)

        Args:
            center_temperature: Temperature at egg center in Celsius

        Returns:
            Readiness degree (0-100)
        """
        if center_temperature < 60:
            # Raw - 0%
            return 0.0
        elif center_temperature < 62:
            # Soft-boiled runny - 0-30%
            progress = (center_temperature - 60) / 2
            return progress * 30
        elif center_temperature < 65:
            # Medium-soft creamy - 30-60%
            progress = (center_temperature - 62) / 3
            return 30 + progress * 30
        elif center_temperature < 70:
            # Medium - 60-85%
            progress = (center_temperature - 65) / 5
            return 60 + progress * 25
        elif center_temperature < 75:
            # Medium-hard - 85-98%
            progress = (center_temperature - 70) / 5
            return 85 + progress * 13
        else:
            # Hard-boiled - 100%
            return 100.0


    @staticmethod
    def get_readiness_description(readiness: float) -> str:
        """
        Get text description of egg readiness.

        Args:
            readiness: Readiness degree (0-100)

        Returns:
            Description string in Russian
        """
        if readiness < 5:
            return "Сырое (жидкий желток)"
        elif readiness < 15:
            return "Всмятку - жидкий желток"
        elif readiness < 35:
            return "Всмятку - мягкий желток"
        elif readiness < 60:
            return "В мешочек - кремовый центр"
        elif readiness < 80:
            return "В мешочек - средней готовности"
        elif readiness < 95:
            return "В мешочек - почти вкрутую"
        else:
            return "Вкрутую - полностью готово"


    @staticmethod
    def get_recommended_time(egg_mass: float, target_readiness: str, egg_initial_temp: float = 20.0) -> tuple:
        """
        Get recommended cooking time for target readiness.

        Based on real egg boiling times at 100°C water temperature.
        Adjusted for initial egg temperature.

        Args:
            egg_mass: Egg mass in grams
            target_readiness: One of "soft", "medium", "hard"
            egg_initial_temp: Initial egg temperature in Celsius (default 20°C)

        Returns:
            Tuple of (min_time_minutes, max_time_minutes)
        """
        # Adjust times based on mass relative to standard 60g egg
        mass_ratio = egg_mass / 60.0
        base_factor = mass_ratio ** 0.4  # Exponent for spherical heat conduction

        # Adjust for initial temperature (20°C is baseline)
        # For colder eggs, increase time; for warmer eggs, decrease time
        temp_factor = 1.0
        if egg_initial_temp < 20:
            # Colder egg needs more time
            temp_factor = 1.0 + (20 - egg_initial_temp) * 0.02  # +2% per degree below 20°C
        elif egg_initial_temp > 20:
            # Warmer egg needs less time
            temp_factor = 1.0 - (egg_initial_temp - 20) * 0.015  # -1.5% per degree above 20°C
            temp_factor = max(0.7, temp_factor)  # Don"t go below 70% of base time

        # Real cooking times at 100°C water:
        # Soft-boiled (runny yolk): 4-6 minutes
        # Medium (creamy yolk): 6-9 minutes
        # Hard-boiled: 10-13 minutes
        base_times = {
            "soft": (4 * base_factor, 6 * base_factor),
            "medium": (7 * base_factor, 9 * base_factor),
            "hard": (10 * base_factor, 13 * base_factor),
        }

        min_time, max_time = base_times.get(target_readiness, (7 * base_factor, 9 * base_factor))
        return (min_time * temp_factor, max_time * temp_factor)


    @staticmethod
    def simulate(params: EggBoilingParams) -> dict:
        """
        Run full simulation and return results.

        Args:
            params: EggBoilingParams instance

        Returns:
            Dictionary with simulation results
        """
        center_temp = EggBoilingModel.calculate_center_temperature(
            params.cooking_time,
            params.water_temperature,
            params.egg_initial_temperature,
            params.egg_mass,
        )

        readiness = EggBoilingModel.calculate_readiness_degree(center_temp)
        description = EggBoilingModel.get_readiness_description(readiness)

        # Determine if egg is ready (at least medium)
        is_medium_ready = readiness >= 66
        is_hard_ready = readiness >= 100

        return {
            "center_temperature": round(center_temp, 1),
            "readiness_degree": round(readiness, 1),
            "readiness_description": description,
            "is_medium_ready": is_medium_ready,
            "is_hard_ready": is_hard_ready,
            "is_ready": is_hard_ready,
        }
