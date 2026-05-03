"""Главное окно приложения Симулятор варки яиц."""

import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
)

from config import WINDOW_WIDTH, WINDOW_HEIGHT, APP_TITLE, SIMULATION_UPDATE_INTERVAL
from egg_boiling import EggBoilingSimulator
from models import EggSize
from ui_widgets import ControlPanel, ResultsPanel



class MainWindow(QMainWindow):
    """Главное окно приложения."""

    def __init__(self, parent=None):
        """Инициализация главного окна."""
        super().__init__(parent)
        self.simulator = EggBoilingSimulator()
        self.setup_ui()
        self.setup_timer()
        self.connect_signals()
        self.control_panel.update_params_info(
            self.simulator.water_temperature,
            self.simulator.egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
        )
        self.update_display()

    def setup_ui(self) -> None:
        """Установка основного макета UI."""
        self.setWindowTitle(APP_TITLE)
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()

        left_layout = QVBoxLayout()
        self.control_panel = ControlPanel()
        left_layout.addWidget(self.control_panel)

        left_widget = QWidget()
        left_widget.setLayout(left_layout)
        main_layout.addWidget(left_widget, 1)

        right_layout = QVBoxLayout()
        right_layout.addWidget(QLabel("<h2>Результат</h2>"))
        self.results_panel = ResultsPanel()
        right_layout.addWidget(self.results_panel)

        right_widget = QWidget()
        right_widget.setLayout(right_layout)
        main_layout.addWidget(right_widget, 1)

        central_widget.setLayout(main_layout)

    def setup_timer(self) -> None:
        """Установка таймера симуляции."""
        self.sim_timer = QTimer()
        self.sim_timer.timeout.connect(self.update_simulation)
        self.sim_timer.start(SIMULATION_UPDATE_INTERVAL)

    def connect_signals(self) -> None:
        """Подключение сигналов UI к слотам."""
        self.control_panel.start_button.clicked.connect(self.on_start_clicked)
        self.control_panel.stop_button.clicked.connect(self.on_stop_clicked)
        self.control_panel.reset_button.clicked.connect(self.on_reset_clicked)

        self.control_panel.size_combo.currentIndexChanged.connect(
            self.on_size_changed
        )
        self.control_panel.custom_mass_spinbox.valueChanged.connect(
            self.on_mass_changed
        )
        self.control_panel.water_temp_spinbox.valueChanged.connect(
            self.on_water_temp_changed
        )
        self.control_panel.egg_initial_temp_spinbox.valueChanged.connect(
            self.on_egg_initial_temp_changed
        )
        self.control_panel.time_spinbox.valueChanged.connect(self.on_time_changed)

    def on_start_clicked(self) -> None:
        """Обработчик клика на кнопку 'Начать готовку'."""
        self.simulator.reset()
        self.simulator.start()
        self.control_panel.set_cooking(True)
        self.control_panel.update_params_info(
            self.simulator.water_temperature,
            self.simulator.egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
        )
        self.control_panel.start_button.setText("Готовка началась...")

    def on_stop_clicked(self) -> None:
        """Обработчик клика на кнопку 'Остановить готовку'."""
        self.simulator.pause()
        self.control_panel.set_cooking(False)
        self.control_panel.update_params_info(
            self.simulator.water_temperature,
            self.simulator.egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
            self.simulator.egg_initial_temperature,
        )
        self.control_panel.start_button.setText("▶ Начать готовку")
        self.update_display()

    def on_reset_clicked(self) -> None:
        """Обработчик клика на кнопку 'Сброс'."""
        self.simulator.reset()
        self.simulator.reset_target_time()
        self.control_panel.time_spinbox.blockSignals(True)
        self.control_panel.time_slider.blockSignals(True)
        self.control_panel.time_spinbox.setValue(0)
        self.control_panel.time_slider.setValue(0)
        self.control_panel.time_spinbox.blockSignals(False)
        self.control_panel.time_slider.blockSignals(False)
        self.control_panel.set_cooking(False)
        self.control_panel.start_button.setText("▶ Начать готовку")
        self.control_panel.update_params_info(
            self.simulator.water_temperature,
            self.simulator.egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
            self.simulator.egg_initial_temperature,
        )
        self.update_display()

    def on_size_changed(self) -> None:
        """Обработчик изменения размера яйца."""
        if not self.simulator.is_running:
            mass = self.control_panel.size_combo.currentData()
            if mass:
                self.simulator.set_egg_size(EggSize(mass))
                self.control_panel.custom_mass_spinbox.blockSignals(True)
                self.control_panel.custom_mass_spinbox.setValue(mass)
                self.control_panel.custom_mass_spinbox.blockSignals(False)
                self.control_panel.update_params_info(
                    self.simulator.water_temperature,
                    self.simulator.egg_mass,
                    self.simulator.cooking_time,
                    self.simulator.target_cooking_time,
                    self.simulator.egg_initial_temperature,
                )

    def on_mass_changed(self) -> None:
        """Обработчик изменения массы яйца."""
        if not self.simulator.is_running:
            mass = self.control_panel.custom_mass_spinbox.value()
            self.simulator.set_custom_mass(mass)
            self.control_panel.update_params_info(
                self.simulator.water_temperature,
                self.simulator.egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
            )

    def on_water_temp_changed(self) -> None:
        """Обработчик изменения температуры воды."""
        if not self.simulator.is_running:
            temp = self.control_panel.water_temp_spinbox.value()
            self.simulator.set_water_temperature(temp)
            self.control_panel.update_params_info(
                self.simulator.water_temperature,
                self.simulator.egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
            )

    def on_egg_initial_temp_changed(self) -> None:
        """Обработчик изменения начальной температуры яйца."""
        if not self.simulator.is_running:
            temp = self.control_panel.egg_initial_temp_spinbox.value()
            self.simulator.set_egg_initial_temperature(temp)
            self.control_panel.update_params_info(
                self.simulator.water_temperature,
                self.simulator.egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
            )

    def on_time_changed(self) -> None:
        """Обработчик изменения времени варки."""
        if not self.simulator.is_running:
            time_minutes = self.control_panel.time_spinbox.value()
            time_seconds = time_minutes * 60
            self.simulator.set_cooking_time(time_seconds)
            self.update_display()
            self.control_panel.update_params_info(
                self.simulator.water_temperature,
                self.simulator.egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
            )

    def update_simulation(self) -> None:
        """Обновление состояния симуляции."""
        if self.simulator.is_running:
            delta_seconds = SIMULATION_UPDATE_INTERVAL / 1000
            # Применить коэффициент скорости
            delta_seconds *= self.control_panel.speed_factor
            self.simulator.increment_time(delta_seconds)

            if (
                self.simulator.target_cooking_time > 0 and
                self.simulator.cooking_time >= self.simulator.target_cooking_time
            ):
                self.simulator.cooking_time = self.simulator.target_cooking_time
                self.simulator.pause()
                self.control_panel.set_cooking(False)
                self.control_panel.start_button.setText("▶ Начать готовку")

            self.control_panel.update_params_info(
                self.simulator.water_temperature,
                self.simulator.egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
            )

        self.update_display()

    def update_display(self) -> None:
        """Обновить все элементы дисплея."""
        result = self.simulator.get_current_result()
        recommended_times = self.simulator.get_recommended_times()
        self.results_panel.update_results(result, recommended_times)


def main():
    """Точка входа приложения."""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
