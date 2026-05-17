"""Business logic for egg boiling simulation."""

from models import EggBoilingModel, EggBoilingParams, EggSize


class EggBoilingSimulator:
    """Manages egg boiling simulation state and execution."""

    def __init__(
        self,
        initial_water_temp: float = 100.0,
        initial_egg_temp: float = 20.0,
    ):
        """
        Initialize simulator.

        Args:
            initial_water_temp: Water temperature in Celsius (default 100°C)
            initial_egg_temp: Egg initial temperature in Celsius (default 20°C)
        """
        self.water_temperature = initial_water_temp
        self.egg_initial_temperature = initial_egg_temp

        self.cooking_time = 0.0
        self.target_cooking_time = 0.0
        self.single_egg_mass = EggSize.MEDIUM.value
        self.egg_count = 1
        self.is_running = False

    @property
    def egg_mass(self) -> float:
        """Calculate total egg mass based on count."""
        return self.single_egg_mass * self.egg_count

    @egg_mass.setter
    def egg_mass(self, value: float):
        """For backward compatibility - sets single egg mass."""
        self.single_egg_mass = value


    def set_egg_size(self, size: EggSize):
        self.single_egg_mass = size.value


    def set_custom_mass(self, grams: float):
        if grams > 0:
            self.single_egg_mass = grams

    def set_egg_count(self, count: int):
        if count > 0:
            self.egg_count = count

    def increment_egg_count(self):
        if self.egg_count < 10:
            self.egg_count += 1

    def decrement_egg_count(self):
        if self.egg_count > 1:
            self.egg_count -= 1


    def set_cooking_time(self, seconds: float):
        if seconds >= 0:
            self.target_cooking_time = seconds


    def set_water_temperature(self, celcius: float):
        self.water_temperature = max(60, min(celcius, 100))


    def set_egg_initial_temperature(self, celcius: float):
        self.egg_initial_temperature = celcius


    def start(self):
        """Start simulation."""
        self.is_running = True


    def pause(self):
        """Pause simulation."""
        self.is_running = False


    def reset(self):
        """Reset elapsed simulation time but keep target cooking time."""
        self.cooking_time = 0.0
        self.is_running = False


    def reset_target_time(self):
        """Reset the target cooking time."""
        self.target_cooking_time = 0.0


    def increment_time(self, delta_seconds: float):
        """
        Increment cooking time.

        Args:
            delta_seconds: Time increment in seconds
        """
        if self.is_running:
            self.cooking_time += delta_seconds


    def get_current_result(self) -> dict:
        """
        Get current simulation result.

        Returns:
            Dictionary with simulation results
        """
        params = EggBoilingParams(
            cooking_time=self.cooking_time,
            egg_mass=self.egg_mass,
            water_temperature=self.water_temperature,
            egg_initial_temperature=self.egg_initial_temperature,
        )

        result = EggBoilingModel.simulate(params)
        result["cooking_time"] = self.cooking_time
        result["target_cooking_time"] = self.target_cooking_time
        result["is_running"] = self.is_running
        return result


    def get_recommended_times(self) -> dict:
        """
        Get recommended cooking times for different readiness levels.

        Returns:
            Dictionary with min/max times for soft, medium, hard
        """
        return {
            "soft": EggBoilingModel.get_recommended_time(self.egg_mass, "soft", self.egg_initial_temperature),
            "medium": EggBoilingModel.get_recommended_time(self.egg_mass, "medium", self.egg_initial_temperature),
            "hard": EggBoilingModel.get_recommended_time(self.egg_mass, "hard", self.egg_initial_temperature),
        }


    def get_state(self) -> dict:
        """
        Get full simulator state.

        Returns:
            Dictionary with all current parameters and results
        """
        result = self.get_current_result()

        return {
            "cooking_time": round(self.cooking_time, 1),
            "cooking_time_minutes": round(self.cooking_time / 60, 1),
            "egg_mass": round(self.egg_mass, 1),
            "water_temperature": self.water_temperature,
            "egg_initial_temperature": self.egg_initial_temperature,
            "is_running": self.is_running,
            **result,
        }
