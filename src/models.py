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
        # Новая реализация: численно найти времена, при которых температура
        # центра яйца пересекает границы, соответствующие целевой готовности.
        # Используем саму модель `calculate_center_temperature` для консистентности.

        # Определяем температурные пороги для категорий (в °C в центре):
        thresholds = {
            "soft": (60.0, 65.0),    # от жидкого желтка до кремового центра
            "medium": (65.0, 70.0),  # в основном схватившийся белок, желток средней консистенции
            "hard": (75.0, 78.0),    # полностью схваченный желток (вкрутую)
        }

        lower_thr, upper_thr = thresholds.get(target_readiness, (65.0, 70.0))

        # Максимальное разумное время (сек) для поиска — 20 минут
        max_time_sec = 20 * 60

        first_reach_lower = None
        first_reach_upper = None

        # Поиск с шагом в 1 секунду для точности
        for t in range(0, max_time_sec + 1):
            center_temp = EggBoilingModel.calculate_center_temperature(
                t, 100.0, egg_initial_temp, egg_mass
            )

            if first_reach_lower is None and center_temp >= lower_thr:
                first_reach_lower = t

            if first_reach_upper is None and center_temp >= upper_thr:
                first_reach_upper = t

            if first_reach_lower is not None and first_reach_upper is not None:
                break

        # Если пороги не достигнуты в пределах max_time, выставляем верхнюю границу в max_time
        if first_reach_lower is None:
            first_reach_lower = max_time_sec
        if first_reach_upper is None:
            # Если верхний порог не достигнут, ставим немного больше нижнего или max
            first_reach_upper = min(first_reach_lower + 120, max_time_sec)

        # Возвращаем в минутах с одной десятичной
        return (round(first_reach_lower / 60.0, 1), round(first_reach_upper / 60.0, 1))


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
