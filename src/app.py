import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
)

from egg_boiling import EggBoilingSimulator
from models import EggSize
from ui_widgets import ControlPanel, ResultsPanel


SIMULATION_UPDATE_INTERVAL = 100


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.simulator = EggBoilingSimulator()
        self.setup_ui()
        self.setup_timer()
        self.connect_signals()
        self.control_panel.update_params_info(
            int(self.simulator.water_temperature),
            self.simulator.single_egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
            egg_count=self.simulator.egg_count,
        )
        self.update_display()


    def setup_ui(self):
        self.setWindowTitle("Симулятор варки яиц")
        self.setGeometry(100, 100, 1000, 800)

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


    def setup_timer(self):
        self.sim_timer = QTimer()
        self.sim_timer.timeout.connect(self.update_simulation)
        self.sim_timer.start(SIMULATION_UPDATE_INTERVAL)


    def connect_signals(self):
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
        self.control_panel.egg_count_spinbox.valueChanged.connect(self.on_egg_count_changed)


    def on_start_clicked(self):
        self.simulator.reset()
        self.simulator.start()
        self.control_panel.set_cooking(True)
        self.control_panel.update_params_info(
            int(self.simulator.water_temperature),
            self.simulator.single_egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
            egg_count=self.simulator.egg_count,
        )
        self.control_panel.start_button.setText("Готовка началась...")


    def on_stop_clicked(self):
        self.simulator.pause()
        self.control_panel.set_cooking(False)
        self.control_panel.update_params_info(
            int(self.simulator.water_temperature),
            self.simulator.single_egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
            self.simulator.egg_initial_temperature,
            self.simulator.egg_count,
        )
        self.control_panel.start_button.setText("▶ Начать готовку")
        self.update_display()


    def on_reset_clicked(self):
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
            int(self.simulator.water_temperature),
            self.simulator.single_egg_mass,
            self.simulator.cooking_time,
            self.simulator.target_cooking_time,
            self.simulator.egg_initial_temperature,
            self.simulator.egg_count,
        )
        self.update_display()


    def on_size_changed(self):
        if not self.simulator.is_running:
            mass = self.control_panel.size_combo.currentData()
            if mass:
                self.simulator.set_egg_size(EggSize(mass))
                self.control_panel.custom_mass_spinbox.blockSignals(True)
                self.control_panel.custom_mass_spinbox.setValue(mass)
                self.control_panel.custom_mass_spinbox.blockSignals(False)
                self.control_panel.update_params_info(
                    int(self.simulator.water_temperature),
                    self.simulator.single_egg_mass,
                    self.simulator.cooking_time,
                    self.simulator.target_cooking_time,
                    self.simulator.egg_initial_temperature,
                    self.simulator.egg_count,
                )


    def on_mass_changed(self):
        if not self.simulator.is_running:
            mass = self.control_panel.custom_mass_spinbox.value()
            self.simulator.set_custom_mass(mass)
            self.control_panel.update_params_info(
                int(self.simulator.water_temperature),
                self.simulator.single_egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
                self.simulator.egg_count,
            )


    def on_water_temp_changed(self):
        if not self.simulator.is_running:
            temp = self.control_panel.water_temp_spinbox.value()
            self.simulator.set_water_temperature(temp)
            self.control_panel.update_params_info(
                int(self.simulator.water_temperature),
                self.simulator.single_egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
                self.simulator.egg_count,
            )


    def on_egg_initial_temp_changed(self):
        if not self.simulator.is_running:
            temp = self.control_panel.egg_initial_temp_spinbox.value()
            self.simulator.set_egg_initial_temperature(temp)
            self.control_panel.update_params_info(
                int(self.simulator.water_temperature),
                self.simulator.single_egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
                self.simulator.egg_count,
            )


    def on_time_changed(self):
        if not self.simulator.is_running:
            time_minutes = self.control_panel.time_spinbox.value()
            time_seconds = time_minutes * 60
            self.simulator.set_cooking_time(time_seconds)
            self.update_display()
            self.control_panel.update_params_info(
                int(self.simulator.water_temperature),
                self.simulator.single_egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
                self.simulator.egg_count,
            )


    def on_egg_count_changed(self):
        if not self.simulator.is_running:
            egg_count = self.control_panel.egg_count_spinbox.value()
            self.simulator.set_egg_count(egg_count)
            self.control_panel.update_params_info(
                int(self.simulator.water_temperature),
                self.simulator.single_egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
                self.simulator.egg_count,
            )
            self.update_display()


    def update_simulation(self):
        if self.simulator.is_running:
            delta_seconds = SIMULATION_UPDATE_INTERVAL / 1000

            delta_seconds *= self.control_panel.speed_factor
            self.simulator.increment_time(delta_seconds)

            # Проверяем текущий результат симуляции
            result = self.simulator.get_current_result()
            readiness_degree = result.get("readiness_degree", 0)

            # Если статус готовности достиг максимума (100%), останавливаем процесс
            if readiness_degree >= 100:
                self.simulator.pause()
                self.control_panel.set_cooking(False)
                self.control_panel.start_button.setText("▶ Начать готовку")
            elif (
                self.simulator.target_cooking_time >= 60.0 and
                self.simulator.cooking_time >= self.simulator.target_cooking_time
            ):
                self.simulator.cooking_time = self.simulator.target_cooking_time
                self.simulator.pause()
                self.control_panel.set_cooking(False)
                self.control_panel.start_button.setText("▶ Начать готовку")

            self.control_panel.update_params_info(
                int(self.simulator.water_temperature),
                self.simulator.single_egg_mass,
                self.simulator.cooking_time,
                self.simulator.target_cooking_time,
                self.simulator.egg_initial_temperature,
                self.simulator.egg_count,
            )

        self.update_display()


    def update_display(self):
        result = self.simulator.get_current_result()
        recommended_times = self.simulator.get_recommended_times()
        self.results_panel.update_results(result, recommended_times, self.simulator.egg_count)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
