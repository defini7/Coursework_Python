"""Custom widgets for the egg boiling GUI."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QBrush, QPen, QPainterPath
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QSlider,
    QSpinBox,
    QComboBox,
    QPushButton,
    QGroupBox
)


class EggVisualization(QWidget):
    """Visual representation of an egg with readiness coloring."""

    def __init__(self, parent=None):
        """Initialize egg visualization widget."""
        super().__init__(parent)
        self.readiness = 0.0
        self.setMinimumSize(150, 180)


    def set_readiness(self, readiness: float):
        """
        Set egg readiness level (0-100).

        Args:
            readiness: Readiness percentage
        """
        self.readiness = max(0, min(100, readiness))
        self.update()


    def paintEvent(self, _):
        """Paint the egg visualization."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        width = self.width()
        height = self.height()
        center_x = width // 2
        center_y = height // 2

        # Create smooth egg shape using multiple bezier curves for a natural egg shape
        egg_path = QPainterPath()

        # Start from top center (more rounded)
        egg_path.moveTo(center_x, center_y - 50)

        # Upper right segment (from top to widest point)
        egg_path.cubicTo(
            center_x + 22, center_y - 48,  # control point 1 - gentle start
            center_x + 42, center_y - 20,  # control point 2 - gradual widening
            center_x + 45, center_y + 15    # end point (widest area)
        )

        # Lower right segment (from widest point to bottom)
        egg_path.cubicTo(
            center_x + 42, center_y + 40,  # control point 1 - smooth transition
            center_x + 25, center_y + 55,  # control point 2 - gentle taper
            center_x, center_y + 58         # bottom point - rounded but distinct
        )

        # Lower left segment (from bottom to widest point)
        egg_path.cubicTo(
            center_x - 25, center_y + 55,  # control point 1 - symmetrical taper
            center_x - 42, center_y + 40,  # control point 2 - smooth transition
            center_x - 45, center_y + 15    # end point (widest area)
        )

        # Upper left segment (from widest point to top)
        egg_path.cubicTo(
            center_x - 42, center_y - 20,  # control point 1 - gradual narrowing
            center_x - 22, center_y - 48,  # control point 2 - gentle finish
            center_x, center_y - 50         # back to top - soft rounded top
        )

        # Draw white egg shell
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.setPen(QPen(Qt.black, 2))
        painter.drawPath(egg_path)

        # Draw yolk in the center (only this changes color)
        yolk_color = MultiEggVisualization._get_color_for_readiness(self.readiness)
        painter.setBrush(QBrush(yolk_color))
        painter.setPen(QPen(yolk_color.darker(150), 1))
        painter.drawEllipse(center_x - 16, center_y - 12, 32, 38)

        painter.end()


class MultiEggVisualization(QWidget):
    """Widget for displaying multiple eggs in a grid layout."""

    def __init__(self, parent=None):
        """Initialize multi-egg visualization widget."""
        super().__init__(parent)
        self.readiness = 0.0
        self.egg_count = 1
        self.setMinimumHeight(220)

    def set_readiness(self, readiness: float):
        """Set readiness level for all eggs."""
        self.readiness = max(0, min(100, readiness))
        self.update()

    def set_egg_count(self, count: int):
        """Set number of eggs to display."""
        self.egg_count = max(1, count)
        self.update()

    def paintEvent(self, _):
        """Paint multiple eggs in a grid."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Calculate egg size and spacing
        egg_width = 60
        egg_height = 75
        margin_x = 10
        margin_y = 10
        spacing_x = 5
        spacing_y = 10

        # Calculate max eggs per row (leave margin for scrollbar/UI)
        available_width = self.width() - 2 * margin_x
        max_per_row = max(1, available_width // (egg_width + spacing_x))

        # Draw each egg
        for i in range(self.egg_count):
            row = i // max_per_row
            col = i % max_per_row

            x = margin_x + col * (egg_width + spacing_x)
            y = margin_y + row * (egg_height + spacing_y)

            self._draw_single_egg(painter, x, y, egg_width, egg_height)

        painter.end()

    def _draw_single_egg(self, painter: QPainter, x: int, y: int, width: int, height: int):
        """Draw a single egg at the specified position."""
        center_x = x + width // 2
        center_y = y + height // 2

        # Scale coordinates for egg drawing
        scale_x = width / 90
        scale_y = height / 116

        # Create egg shape (scaled version of original)
        egg_path = QPainterPath()
        egg_path.moveTo(center_x, center_y - 50 * scale_y)

        # Upper right
        egg_path.cubicTo(
            center_x + 22 * scale_x, center_y - 48 * scale_y,
            center_x + 42 * scale_x, center_y - 20 * scale_y,
            center_x + 45 * scale_x, center_y + 15 * scale_y,
        )

        # Lower right
        egg_path.cubicTo(
            center_x + 42 * scale_x, center_y + 40 * scale_y,
            center_x + 25 * scale_x, center_y + 55 * scale_y,
            center_x, center_y + 58 * scale_y,
        )

        # Lower left
        egg_path.cubicTo(
            center_x - 25 * scale_x, center_y + 55 * scale_y,
            center_x - 42 * scale_x, center_y + 40 * scale_y,
            center_x - 45 * scale_x, center_y + 15 * scale_y,
        )

        # Upper left
        egg_path.cubicTo(
            center_x - 42 * scale_x, center_y - 20 * scale_y,
            center_x - 22 * scale_x, center_y - 48 * scale_y,
            center_x, center_y - 50 * scale_y,
        )

        # Draw egg shell
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.setPen(QPen(Qt.black, 1))
        painter.drawPath(egg_path)

        # Draw yolk
        yolk_color = MultiEggVisualization._get_color_for_readiness(self.readiness)
        painter.setBrush(QBrush(yolk_color))
        painter.setPen(QPen(yolk_color.darker(150), 1))
        painter.drawEllipse(
            int(center_x - 16 * scale_x),
            int(center_y - 12 * scale_y),
            int(32 * scale_x),
            int(38 * scale_y)
        )


    @staticmethod
    def _get_color_for_readiness(readiness: float) -> QColor:
        """
        Get color based on readiness level.

        Args:
            readiness: Readiness percentage (0-100)

        Returns:
            QColor object
        """
        if readiness < 10:
            # Raw - yellow/orange
            return QColor(255, 200, 50)
        elif readiness < 40:
            # Soft-boiled - light yellow
            return QColor(255, 230, 100)
        elif readiness < 70:
            # Medium - pale yellow
            return QColor(255, 240, 150)
        else:
            # Hard-boiled - pale
            return QColor(255, 250, 200)
        

    @staticmethod
    def _get_shell_color_for_readiness(readiness: float) -> QColor:
        """
        Get shell tint color based on readiness.

        Args:
            readiness: Readiness percentage

        Returns:
            QColor shell color
        """
        if readiness < 20:
            return QColor(255, 255, 255)
        elif readiness < 50:
            return QColor(255, 245, 235)
        elif readiness < 80:
            return QColor(255, 238, 210)
        else:
            return QColor(255, 237, 190)


class ReadinessScale(QWidget):
    """Visual scale showing readiness level."""

    def __init__(self, parent=None):
        """Initialize readiness scale widget."""
        super().__init__(parent)
        self.readiness = 0.0
        self.setMinimumHeight(80)
        self.setStyleSheet("background-color: white; border: 1px solid #ccc;")


    def set_readiness(self, readiness: float):
        """
        Set readiness level.

        Args:
            readiness: Readiness percentage
        """
        self.readiness = max(0, min(100, readiness))
        self.update()


    def paintEvent(self, event):
        """Рисование шкалы готовности."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        width = self.width()
        height = self.height()
        margin_x = 20
        margin_y = 15
        bar_height = 30
        bar_width = width - 2 * margin_x

        # Рисование подписи шкалы
        painter.setPen(QPen(Qt.white))
        painter.setFont(painter.font())
        painter.drawText(margin_x, margin_y, "Степень готовности:")

        # Рисование фоновой полосы
        painter.setBrush(QBrush(QColor(230, 230, 230)))
        painter.setPen(QPen(QColor(100, 100, 100), 1))
        painter.drawRect(margin_x, margin_y + 25, bar_width, bar_height)

        # Рисование заполненной части с цветовым градиентом на основе готовности
        if self.readiness > 0:
            fill_width = bar_width * (self.readiness / 100)
            fill_color = self._get_fill_color(self.readiness)
            painter.setBrush(QBrush(fill_color))
            painter.setPen(QPen(fill_color, 0))
            painter.drawRect(margin_x, margin_y + 25, fill_width, bar_height)

        # Рисование процента в центре
        painter.setPen(QPen(Qt.black))
        text = f"{int(self.readiness)}%"
        painter.drawText(
            margin_x, margin_y + 25,
            bar_width, bar_height,
            Qt.AlignCenter,
            text
        )

        # Рисование индикаторов этапов
        painter.setPen(QPen(QColor(150, 150, 150), 1))
        painter.setFont(painter.font())
        painter.setFont(painter.font())
        
        stages = [
            (0, "Сырое"),
            (25, "Мягкое"),
            (50, "Жидкое"),
            (75, "Среднее"),
            (100, "Твёрдое"),
        ]
        
        for percent, label in stages:
            x = margin_x + bar_width * (percent / 100)
            painter.drawLine(int(x), margin_y + 25, int(x), margin_y + 20)
            painter.drawText(int(x) - 15, margin_y + 65, 30, 15, Qt.AlignCenter, label)

        painter.end()


    @staticmethod
    def _get_fill_color(readiness: float) -> QColor:
        """Get color based on readiness percentage."""
        if readiness < 20:
            # Raw - orange
            return QColor(255, 100, 50)
        elif readiness < 40:
            # Soft-boiled - lighter orange
            return QColor(255, 150, 80)
        elif readiness < 60:
            # Runny - yellow-orange
            return QColor(255, 180, 100)
        elif readiness < 80:
            # Medium - light yellow
            return QColor(255, 210, 120)
        else:
            # Hard-boiled - pale yellow
            return QColor(255, 240, 150)


class ControlPanel(QWidget):
    """Панель управления для установки параметров варки яйца."""

    def __init__(self, parent=None):
        """Инициализация панели управления."""
        super().__init__(parent)
        self.is_cooking = False
        self.speed_factor = 1.0  # Коэффициент скорости симуляции
        self.setup_ui()


    def setup_ui(self):
        """Установка компонентов UI."""
        layout = QVBoxLayout()

        # Заголовок этапа
        self.stage_label = QLabel("<h3>Установка параметров</h3>")
        layout.addWidget(self.stage_label)

        # Время варки
        time_group = self._create_time_control()
        layout.addWidget(time_group)

        # Размер яйца
        mass_group = self._create_mass_control()
        layout.addWidget(mass_group)

        # Количество яиц
        egg_count_group = self._create_egg_count_control()
        layout.addWidget(egg_count_group)

        # Температура воды
        water_temp_group = self._create_temperature_control()
        layout.addWidget(water_temp_group)

        # Начальная температура яйца
        egg_temp_group = self._create_egg_initial_temperature_control()
        layout.addWidget(egg_temp_group)

        # Скорость симуляции
        speed_group = self._create_speed_control()
        layout.addWidget(speed_group)

        # Кнопки
        button_layout = QHBoxLayout()
        self.start_button = QPushButton("▶ Начать готовку")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #45a049; }
        """)
        self.stop_button = QPushButton("⏹ Остановить")
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #da190b; }
        """)
        self.reset_button = QPushButton("🔄 Сброс параметров")

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.reset_button)
        layout.addLayout(button_layout)

        # Инфо о параметрах
        info_group = QGroupBox("Текущие параметры")
        info_layout = QVBoxLayout()
        self.params_info_label = QLabel(
            "Температура воды: 100°C\n"
            "Начальная температура яйца: 20°C\n"
            "Размер яйца: Среднее (60г)\n"
            "Время: 0:00"
        )
        info_layout.addWidget(self.params_info_label)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        layout.addStretch()
        self.setLayout(layout)


    def set_cooking(self, is_cooking: bool):
        """Установить статус готовки."""
        self.is_cooking = is_cooking
        
        # Блоkировать/разблокировать элементы управления параметрами
        self.time_slider.setEnabled(not is_cooking)
        self.time_spinbox.setEnabled(not is_cooking)
        self.size_combo.setEnabled(not is_cooking)
        self.custom_mass_spinbox.setEnabled(not is_cooking)
        self.water_temp_slider.setEnabled(not is_cooking)
        self.water_temp_spinbox.setEnabled(not is_cooking)
        self.egg_initial_temp_slider.setEnabled(not is_cooking)
        self.egg_initial_temp_spinbox.setEnabled(not is_cooking)
        self.speed_combo.setEnabled(not is_cooking)
        self.egg_count_spinbox.setEnabled(not is_cooking)
        
        # Переключить кнопки
        self.start_button.setEnabled(not is_cooking)
        self.stop_button.setEnabled(is_cooking)
        self.reset_button.setEnabled(True)
        
        # Обновить этап
        if is_cooking:
            self.stage_label.setText("<h3>Готовка в процессе...</h3>")
        else:
            self.stage_label.setText("<h3>Установка параметров</h3>")


    def update_params_info(
        self,
        water_temp: int,
        egg_mass: float,
        cooking_time: float,
        target_time: float = 0.0,
        egg_initial_temp: float = 20.0,
        egg_count: int = 1,
    ):
        """Обновить информацию о параметрах."""
        elapsed_min = int(cooking_time / 60)
        elapsed_sec = int(cooking_time) % 60
        if target_time > 0:
            target_min = int(target_time / 60)
            target_sec = int(target_time) % 60
            time_text = f"{elapsed_min}:{elapsed_sec:02d} / {target_min}:{target_sec:02d}"
        else:
            time_text = f"{elapsed_min}:{elapsed_sec:02d}"

        self.params_info_label.setText(
            f"🌡️ Температура воды: {water_temp}°C\n"
            f"🌡️ Начальная температура яйца: {egg_initial_temp}°C\n"
            f"🥚 Размер яйца: {egg_mass:.0f}г (x{egg_count})\n"
            f"⏱️ Время варки: {time_text}\n" 
            f"⚡ Скорость: {self.speed_factor}x"
        )


    def _create_time_control(self) -> QGroupBox:
        """Создать группу управления временем варки."""
        group = QGroupBox("Время варки (минуты)")
        layout = QHBoxLayout()

        self.time_slider = QSlider(Qt.Horizontal)
        self.time_slider.setMinimum(0)
        self.time_slider.setMaximum(60)
        self.time_slider.setValue(0)

        self.time_spinbox = QSpinBox()
        self.time_spinbox.setMinimum(0)
        self.time_spinbox.setMaximum(60)

        self.time_slider.valueChanged.connect(
            lambda: self.time_spinbox.setValue(self.time_slider.value())
        )
        self.time_spinbox.valueChanged.connect(
            lambda: self.time_slider.setValue(self.time_spinbox.value())
        )

        layout.addWidget(QLabel("Время:"))
        layout.addWidget(self.time_slider)
        layout.addWidget(self.time_spinbox)

        group.setLayout(layout)
        return group
    

    def _create_egg_initial_temperature_control(self) -> QGroupBox:
        """Создать группу управления начальной температурой яйца."""
        group = QGroupBox("Начальная температура яйца (°C)")
        layout = QHBoxLayout()

        self.egg_initial_temp_slider = QSlider(Qt.Horizontal)
        self.egg_initial_temp_slider.setMinimum(0)
        self.egg_initial_temp_slider.setMaximum(50)
        self.egg_initial_temp_slider.setValue(20)

        self.egg_initial_temp_spinbox = QSpinBox()
        self.egg_initial_temp_spinbox.setMinimum(0)
        self.egg_initial_temp_spinbox.setMaximum(50)
        self.egg_initial_temp_spinbox.setValue(20)
        self.egg_initial_temp_spinbox.setSuffix("°C")

        self.egg_initial_temp_slider.valueChanged.connect(
            lambda: self.egg_initial_temp_spinbox.setValue(self.egg_initial_temp_slider.value())
        )
        self.egg_initial_temp_spinbox.valueChanged.connect(
            lambda: self.egg_initial_temp_slider.setValue(self.egg_initial_temp_spinbox.value())
        )

        layout.addWidget(QLabel("Начальная: "))
        layout.addWidget(self.egg_initial_temp_slider)
        layout.addWidget(self.egg_initial_temp_spinbox)

        group.setLayout(layout)
        return group
    

    def _create_speed_control(self) -> QGroupBox:
        """Создать группу управления скоростью симуляции."""
        group = QGroupBox("Скорость симуляции")
        layout = QHBoxLayout()

        self.speed_combo = QComboBox()
        self.speed_combo.addItem("1x (Реальное время)", 1.0)
        self.speed_combo.addItem("2x", 2.0)
        self.speed_combo.addItem("5x", 5.0)
        self.speed_combo.addItem("10x", 10.0)
        self.speed_combo.addItem("20x", 20.0)
        self.speed_combo.setCurrentIndex(0)

        self.speed_combo.currentIndexChanged.connect(self._on_speed_changed)

        layout.addWidget(QLabel("Скорость:"))
        layout.addWidget(self.speed_combo)

        group.setLayout(layout)
        return group
    

    def _on_speed_changed(self):
        """Обработчик изменения скорости."""
        self.speed_factor = self.speed_combo.currentData()


    def _create_mass_control(self) -> QGroupBox:
        """Создать группу управления размером яйца."""
        group = QGroupBox("Размер яйца")
        layout = QHBoxLayout()

        self.size_combo = QComboBox()
        self.size_combo.addItem("Маленькое (50г)", 50)
        self.size_combo.addItem("Среднее (60г)", 60)
        self.size_combo.addItem("Большое (70г)", 70)
        self.size_combo.setCurrentIndex(1)

        self.custom_mass_spinbox = QSpinBox()
        self.custom_mass_spinbox.setMinimum(20)
        self.custom_mass_spinbox.setMaximum(150)
        self.custom_mass_spinbox.setValue(60)
        self.custom_mass_spinbox.setSuffix(" г")

        layout.addWidget(QLabel("Предустановка:"))
        layout.addWidget(self.size_combo)
        layout.addWidget(QLabel("Пользовательское:"))
        layout.addWidget(self.custom_mass_spinbox)

        group.setLayout(layout)
        return group
    

    def _create_egg_count_control(self) -> QGroupBox:
        """Создать группу управления количеством яиц."""
        group = QGroupBox("Количество яиц")
        layout = QHBoxLayout()

        self.egg_count_spinbox = QSpinBox()
        self.egg_count_spinbox.setMinimum(1)
        self.egg_count_spinbox.setMaximum(10)
        self.egg_count_spinbox.setValue(1)
        self.egg_count_spinbox.setMinimumWidth(50)

        layout.addWidget(QLabel("Яиц:"))
        layout.addWidget(self.egg_count_spinbox)
        layout.addStretch()

        group.setLayout(layout)
        return group

    def _create_temperature_control(self) -> QGroupBox:
        """Создать группу управления температурой воды."""
        group = QGroupBox("Температура воды (°C)")
        layout = QHBoxLayout()

        self.water_temp_slider = QSlider(Qt.Horizontal)
        self.water_temp_slider.setMinimum(60)
        self.water_temp_slider.setMaximum(100)
        self.water_temp_slider.setValue(100)

        self.water_temp_spinbox = QSpinBox()
        self.water_temp_spinbox.setMinimum(60)
        self.water_temp_spinbox.setMaximum(100)
        self.water_temp_spinbox.setValue(100)
        self.water_temp_spinbox.setSuffix("°C")

        self.water_temp_slider.valueChanged.connect(
            lambda: self.water_temp_spinbox.setValue(self.water_temp_slider.value())
        )
        self.water_temp_spinbox.valueChanged.connect(
            lambda: self.water_temp_slider.setValue(self.water_temp_spinbox.value())
        )

        layout.addWidget(QLabel("Температура:"))
        layout.addWidget(self.water_temp_slider)
        layout.addWidget(self.water_temp_spinbox)

        group.setLayout(layout)
        return group


class ResultsPanel(QWidget):
    """Panel displaying simulation results."""

    def __init__(self, parent=None):
        """Initialize results panel."""
        super().__init__(parent)
        self.setup_ui()


    def setup_ui(self):
        """Установка компонентов UI."""
        layout = QVBoxLayout()

        # Группа результатов
        results_group = QGroupBox("Результаты симуляции")
        results_layout = QVBoxLayout()

        self.temp_label = QLabel("Температура центра: --°C")
        self.readiness_label = QLabel("Готовность: --")
        self.status_label = QLabel("Статус: Готово к старту")

        results_layout.addWidget(self.temp_label)
        results_layout.addWidget(self.readiness_label)
        results_layout.addWidget(self.status_label)

        results_group.setLayout(results_layout)
        layout.addWidget(results_group)

        # Группа рекомендуемых времён
        times_group = QGroupBox("Рекомендуемые времена варки")
        times_layout = QVBoxLayout()

        self.soft_label = QLabel("Всмятку: --")
        self.medium_label = QLabel("В мешочек: --")
        self.hard_label = QLabel("Вкрутую: --")

        times_layout.addWidget(self.soft_label)
        times_layout.addWidget(self.medium_label)
        times_layout.addWidget(self.hard_label)

        times_group.setLayout(times_layout)
        layout.addWidget(times_group)

        # Readiness scale
        self.readiness_scale = ReadinessScale()
        layout.addWidget(self.readiness_scale)

        # Multi-egg visualization
        self.egg_viz = MultiEggVisualization()
        layout.addWidget(self.egg_viz)

        self.setLayout(layout)
        

    def update_results(self, result: dict, recommended_times: dict | None = None, egg_count: int = 1):
        """
        Обновить дисплей с результатами.

        Args:
            result: Словарь с результатами симуляции
            recommended_times: Словарь с рекомендуемыми временами
            egg_count: Количество яиц
        """
        temp = result.get("center_temperature", 0)
        readiness = result.get("readiness_degree", 0)
        description = result.get("readiness_description", "Unknown")

        self.temp_label.setText(f"Температура центра: {temp}°C")
        self.readiness_label.setText(f"Готовность: {int(readiness)}% - {description}")

        is_running = result.get("is_running", False)
        is_hard_ready = result.get("is_hard_ready", False)
        cooking_time = result.get("cooking_time", 0)
        target_time = result.get("target_cooking_time", 0)

        if is_hard_ready:
            status = "Вкрутую готово! ✓"
        elif is_running:
            status = "Варится..."
        elif target_time > 0 and cooking_time >= target_time:
            status = "Готовка завершена"
        elif cooking_time > 0:
            status = "Остановлено"
        else:
            status = "Готово к старту"

        self.status_label.setText(f"Статус: {status}")

        # Обновить рекомендуемые времена, если предоставлены
        if recommended_times:
            soft_min, soft_max = recommended_times.get("soft", (0, 0))
            medium_min, medium_max = recommended_times.get("medium", (0, 0))
            hard_min, hard_max = recommended_times.get("hard", (0, 0))

            self.soft_label.setText(
                f"Всмятку: {soft_min:.1f} - {soft_max:.1f} мин"
            )
            self.medium_label.setText(
                f"В мешочек: {medium_min:.1f} - {medium_max:.1f} мин"
            )
            self.hard_label.setText(
                f"Вкрутую: {hard_min:.1f} - {hard_max:.1f} мин"
            )

        self.readiness_scale.set_readiness(readiness)
        self.egg_viz.set_readiness(readiness)
        self.egg_viz.set_egg_count(egg_count)
