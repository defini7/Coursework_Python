"""Математические модели процесса варки яйца."""

import math
from dataclasses import dataclass
from enum import Enum


class EggSize(Enum):
    """Категории размеров яйца."""

    SMALL = 50  # грамм
    MEDIUM = 60  # грамм
    LARGE = 70  # грамм


@dataclass
class EggBoilingParams:
    """Параметры для симуляции варки яйца."""

    cooking_time: float  # секунд
    egg_mass: float  # грамм
    water_temperature: float  # градусов Цельсия
    egg_initial_temperature: float  # градусов Цельсия


class EggBoilingModel:
    """Модель процесса варки яйца на основе реалистичной теплопередачи."""

    # Константы теплопередачи на основе термодинамики яйца
    # Учитывает сферическое теплопроводное проникновение в желток яйца
    HEAT_CONDUCTIVITY = 0.5  # W/(m·K) - теплопроводность яйца
    DENSITY = 1050  # kg/m³ - плотность яйца (слегка больше плотности воды)
    SPECIFIC_HEAT = 3700  # J/(kg·K) - теплоемкость, близкая к воде
    HEAT_DIFFUSIVITY_SCALE = 3.0  # калибровочный коэффициент для реалистичной скорости нагрева яйца


    @staticmethod
    def calculate_center_temperature(
        cooking_time: float,
        water_temp: float,
        initial_egg_temp: float,
        egg_mass: float,
    ) -> float:
        """
        Вычислить температуру в центре яйца с учетом реалистичной тепловой диффузии.

        Реализует закон Фурье для сферической геометрии.
        Моделирует температуру в центре яйца как функцию времени.

        Args:
            cooking_time: Время в секундах
            water_temp: Температура воды в градусах Цельсия
            initial_egg_temp: Начальная температура яйца в градусах Цельсия
            egg_mass: Масса яйца в граммах

        Returns:
            Температура в центре в градусах Цельсия
        """
        if cooking_time <= 0:
            return initial_egg_temp

        # Преобразование массы в объем: V = m / ρ
        mass_kg = egg_mass / 1000
        volume_m3 = mass_kg / EggBoilingModel.DENSITY
        
        # Для сферы: V = 4/3 * π * r³, значит r = (3*V / 4π)^(1/3)
        radius = (3 * volume_m3 / (4 * math.pi)) ** (1/3)

        # Тепловая диффузивность: α = k / (ρ * c)
        thermal_diffusivity = (
            EggBoilingModel.HEAT_CONDUCTIVITY /
            (EggBoilingModel.DENSITY * EggBoilingModel.SPECIFIC_HEAT)
        )
        effective_diffusivity = thermal_diffusivity * EggBoilingModel.HEAT_DIFFUSIVITY_SCALE

        # Для сферической теплопроводности к центру:
        # Число Фурье (безразмерное время): Fo = α*t / r²
        fourier_number = effective_diffusivity * cooking_time / (radius ** 2)

        # Температура в центре сферы при постоянной температуре поверхности
        # Нормализованная температура: θ = (T - T_initial) / (T_water - T_initial)
        # Для сферы: θ ≈ (π / 2*Fo)^0.5 * sin(π*√Fo) / √Fo для малого Fo
        # Или более простое приближение: θ = 1 - exp(-π²*Fo/4) для центра
        
        temp_diff = water_temp - initial_egg_temp
        
        # Более точное рядовое решение для температуры в центре
        if fourier_number < 0.2:
            # Решение в ряд для малых чисел Фурье
            theta = 1 - math.exp(-fourier_number * math.pi ** 2 / 4)
        else:
            # Асимптотическое решение — стремится к 1 при увеличении Fo
            theta = 1 - (2 / math.pi) * math.exp(-fourier_number * math.pi ** 2 / 4)

        center_temp = initial_egg_temp + theta * temp_diff

        return min(center_temp, water_temp)


    @staticmethod
    def calculate_readiness_degree(center_temperature: float) -> float:
        """
        Вычислить степень готовности яйца (0-100%).

        На основе реальных температур денатурации белков яйца:
        - < 60°C: Сырое (желток полностью жидкий)
        - 60-62°C: Всмятку (жидкий желток, схватившийся белок)
        - 62-65°C: Средне-мягкое (кремовый центр желтка, белок в основном схвачен)
        - 65-70°C: Среднее (желток в основном схвачен, бледный желтый центр)
        - 70-75°C: Средне-крутое (в основном готово, центр слегка кремовый)
        - > 75°C: Вкрутую (полностью готово, бледный желток)

        Args:
            center_temperature: Температура в центре яйца в градусах Цельсия

        Returns:
            Степень готовности (0-100)
        """
        if center_temperature < 60:
            # Сырое - 0%
            return 0.0
        elif center_temperature < 62:
            # Всмятку, жидкий желток - 0-30%
            progress = (center_temperature - 60) / 2
            return progress * 30
        elif center_temperature < 65:
            # Средне-мягкое, кремовый центр - 30-60%
            progress = (center_temperature - 62) / 3
            return 30 + progress * 30
        elif center_temperature < 70:
            # Среднее - 60-85%
            progress = (center_temperature - 65) / 5
            return 60 + progress * 25
        elif center_temperature < 75:
            # Средне-крутое - 85-98%
            progress = (center_temperature - 70) / 5
            return 85 + progress * 13
        else:
            # Вкрутую - 100%
            return 100.0


    @staticmethod
    def get_readiness_description(readiness: float) -> str:
        """
        Получить текстовое описание готовности яйца.

        Args:
            readiness: Степень готовности (0-100)

        Returns:
            Строка описания на русском языке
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
        Получить рекомендованное время варки для заданной готовности.

        На основе реальных времен варки яиц при 100°C воды.
        С учетом начальной температуры яйца.

        Args:
            egg_mass: Масса яйца в граммах
            target_readiness: Одна из строк "soft", "medium", "hard"
            egg_initial_temp: Начальная температура яйца в градусах Цельсия (по умолчанию 20°C)

        Returns:
            Кортеж (min_time_minutes, max_time_minutes)
        """
        # Корректировать время в зависимости от массы относительно стандартного яйца 60 г
        mass_ratio = egg_mass / 60.0
        base_factor = mass_ratio ** 0.4  # Показатель для сферической теплопроводности

        # Корректировка по начальной температуре (20°C - база)
        # Для холодных яиц увеличить время, для теплых уменьшить
        temp_factor = 1.0
        if egg_initial_temp < 20:
            # Холодное яйцо требует больше времени
            temp_factor = 1.0 + (20 - egg_initial_temp) * 0.02  # +2% за градус ниже 20°C
        elif egg_initial_temp > 20:
            # Теплое яйцо требует меньше времени
            temp_factor = 1.0 - (egg_initial_temp - 20) * 0.015  # -1,5% за градус выше 20°C
            temp_factor = max(0.7, temp_factor)  # Не опускаться ниже 70% базового времени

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
        Запустить полную симуляцию и вернуть результаты.

        Args:
            params: Экземпляр EggBoilingParams

        Returns:
            Словарь с результатами симуляции
        """
        center_temp = EggBoilingModel.calculate_center_temperature(
            params.cooking_time,
            params.water_temperature,
            params.egg_initial_temperature,
            params.egg_mass,
        )

        readiness = EggBoilingModel.calculate_readiness_degree(center_temp)
        description = EggBoilingModel.get_readiness_description(readiness)

        # Определить, готово ли яйцо (по крайней мере среднее)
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
