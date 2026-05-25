from models import EggBoilingModel, EggBoilingParams, EggSize


class EggBoilingSimulator:
    def __init__(
        self,
        initial_water_temp: float = 100.0,
        initial_egg_temp: float = 20.0,
    ):
        """
        Инициализация симулятора.

        Args:
            initial_water_temp: Температура воды в градусах Цельсия (по умолчанию 100°C)
            initial_egg_temp: Начальная температура яйца в градусах Цельсия (по умолчанию 20°C)
        """
        self.water_temperature = initial_water_temp
        self.egg_initial_temperature = initial_egg_temp

        self.cooking_time = 0.0
        self.target_cooking_time = 60.0
        self.single_egg_mass = EggSize.MEDIUM.value
        self.egg_count = 1
        self.is_running = False

    @property
    def egg_mass(self) -> float:
        return self.single_egg_mass * self.egg_count

    @egg_mass.setter
    def egg_mass(self, value: float):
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
        if seconds >= 60:
            self.target_cooking_time = seconds


    def set_water_temperature(self, celcius: float):
        self.water_temperature = max(60, min(celcius, 100))


    def set_egg_initial_temperature(self, celcius: float):
        self.egg_initial_temperature = celcius


    def start(self):
        self.is_running = True


    def pause(self):
        self.is_running = False


    def reset(self):
        """Сбросить прошедшее время симуляции, оставив целевое время варки."""
        self.cooking_time = 0.0
        self.is_running = False


    def reset_target_time(self):
        self.target_cooking_time = 60.0


    def increment_time(self, delta_seconds: float):
        """
        Увеличить время варки.

        Args:
            delta_seconds: Приращение времени в секундах
        """
        if self.is_running:
            self.cooking_time += delta_seconds


    def get_current_result(self) -> dict:
        """
        Получить текущий результат симуляции.

        Returns:
            Словарь с результатами симуляции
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
        Получить рекомендованные времена варки для разных степеней готовности.

        Returns:
            Словарь с минимальными и максимальными временами для мягкого, среднего и вкрутую
        """
        return {
            "soft": EggBoilingModel.get_recommended_time(self.egg_mass, "soft", self.egg_initial_temperature),
            "medium": EggBoilingModel.get_recommended_time(self.egg_mass, "medium", self.egg_initial_temperature),
            "hard": EggBoilingModel.get_recommended_time(self.egg_mass, "hard", self.egg_initial_temperature),
        }


    def get_state(self) -> dict:
        """
        Получить полный статус симулятора.

        Returns:
            Словарь со всеми текущими параметрами и результатами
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
