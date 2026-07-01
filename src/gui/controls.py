from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QSlider, QLabel, QGroupBox, QGridLayout, QCheckBox
)
from PySide6.QtCore import Qt, Signal

from ..utils.constants import EQ_BANDS, PRESETS
from ..utils.helpers import format_time

# Shared Styles
BUTTON_STYLE = """
    QPushButton { background-color: #333333; color: white; border: none; padding: 8px 16px; border-radius: 4px; font-weight: bold; }
    QPushButton:hover { background-color: #1DB954; color: black; }
    QPushButton:pressed { background-color: #1AA34A; }
"""
ACTIVE_PRESET_STYLE = """
    QPushButton { background-color: #1DB954; color: black; border: none; padding: 8px 16px; border-radius: 4px; font-weight: bold; }
"""
INACTIVE_PRESET_STYLE = """
    QPushButton { background-color: #282828; color: #B3B3B3; border-radius: 4px; padding: 8px 16px; }
    QPushButton:hover { background-color: #3E3E3E; color: white; }
"""

class TransportControls(QWidget):
    """
    Toolbar for playback and file operations, including timeline slider.
    """
    on_load_clicked = Signal()
    on_play_clicked = Signal()
    on_pause_clicked = Signal()
    on_stop_clicked = Signal()
    on_save_clicked = Signal()
    on_seek = Signal(float) # Emits time in seconds
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(10, 10, 10, 10)
        
        # Buttons Row
        self.btn_row = QHBoxLayout()
        self.btn_load = QPushButton("Load Audio")
        self.btn_play = QPushButton("Play")
        self.btn_pause = QPushButton("Pause")
        self.btn_stop = QPushButton("Stop")
        self.btn_save = QPushButton("Save Processed")
        
        for btn in [self.btn_load, self.btn_play, self.btn_pause, self.btn_stop, self.btn_save]:
            btn.setStyleSheet(BUTTON_STYLE)
            self.btn_row.addWidget(btn)
            
        self.btn_row.addStretch()
        self.layout.addLayout(self.btn_row)
        
        # Timeline Row
        self.timeline_row = QHBoxLayout()
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setStyleSheet("color: #B3B3B3; font-family: monospace; font-size: 14px;")
        
        self.timeline_slider = QSlider(Qt.Horizontal)
        self.timeline_slider.setRange(0, 1000) # 1000 steps for smooth sliding
        self.timeline_slider.setStyleSheet("""
            QSlider::groove:horizontal { background: #333333; height: 6px; border-radius: 3px; }
            QSlider::handle:horizontal { background: #1DB954; width: 14px; margin: -4px 0; border-radius: 7px; }
            QSlider::sub-page:horizontal { background: #1DB954; height: 6px; border-radius: 3px; }
        """)
        
        self.timeline_row.addWidget(self.timeline_slider)
        self.timeline_row.addWidget(self.time_label)
        self.layout.addLayout(self.timeline_row)
        
        # Connect signals
        self.btn_load.clicked.connect(self.on_load_clicked.emit)
        self.btn_play.clicked.connect(self.on_play_clicked.emit)
        self.btn_pause.clicked.connect(self.on_pause_clicked.emit)
        self.btn_stop.clicked.connect(self.on_stop_clicked.emit)
        self.btn_save.clicked.connect(self.on_save_clicked.emit)
        
        # We only want to seek when the user releases the slider to prevent glitching
        self.timeline_slider.sliderReleased.connect(self._handle_seek)
        
        self.total_duration = 0.0
        self.is_updating_slider = False # Prevents feedback loop
        
    def _handle_seek(self):
        if self.total_duration > 0:
            val = self.timeline_slider.value()
            time_sec = (val / 1000.0) * self.total_duration
            self.on_seek.emit(time_sec)
            
    def update_time(self, current_sec: float, total_sec: float):
        self.total_duration = total_sec
        self.time_label.setText(f"{format_time(current_sec)} / {format_time(total_sec)}")
        
        if total_sec > 0 and not self.timeline_slider.isSliderDown():
            self.is_updating_slider = True
            self.timeline_slider.setValue(int((current_sec / total_sec) * 1000))
            self.is_updating_slider = False

class EqualizerControls(QWidget):
    """
    Widget containing graphic EQ, macros, presets, and immersive sound.
    """
    gain_changed = Signal(int, float)
    immersive_toggled = Signal(bool)
    immersive_speed_changed = Signal(float)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(10, 0, 10, 10)
        
        # --- TOP PANELS: Macros & Immersive ---
        self.top_panels = QHBoxLayout()
        
        # 1. Enhance Sound (Bass, Mid, Treble)
        self.enhance_group = QGroupBox("Enhance Sound (Macros)")
        self.enhance_group.setStyleSheet("QGroupBox { color: #E0E0E0; font-weight: bold; }")
        self.enhance_layout = QHBoxLayout(self.enhance_group)
        
        self.macro_sliders = {}
        for name in ["Bass", "Mid", "Treble"]:
            vbox = QVBoxLayout()
            lbl_val = QLabel("0.0 dB")
            lbl_val.setAlignment(Qt.AlignCenter)
            lbl_val.setStyleSheet("color: #E0E0E0; font-size: 10px;")
            
            slider = QSlider(Qt.Vertical)
            slider.setRange(-120, 120)
            slider.setValue(0)
            slider.setMinimumHeight(80)
            
            lbl_name = QLabel(name)
            lbl_name.setAlignment(Qt.AlignCenter)
            lbl_name.setStyleSheet("color: #B3B3B3; font-size: 11px;")
            
            slider.valueChanged.connect(lambda val, n=name, lbl=lbl_val: self._on_macro_changed(n, val, lbl))
            
            vbox.addWidget(lbl_val)
            vbox.addWidget(slider, alignment=Qt.AlignHCenter)
            vbox.addWidget(lbl_name)
            self.enhance_layout.addLayout(vbox)
            self.macro_sliders[name] = slider
            
        # 2. Immersive 8D Audio
        self.immersive_group = QGroupBox("Spatial Audio")
        self.immersive_group.setStyleSheet("QGroupBox { color: #E0E0E0; font-weight: bold; }")
        self.immersive_layout = QVBoxLayout(self.immersive_group)
        
        self.chk_immersive = QCheckBox("Enable 8D Immersive Mode")
        self.chk_immersive.setStyleSheet("color: #1DB954; font-weight: bold;")
        self.chk_immersive.toggled.connect(self.immersive_toggled.emit)
        
        self.lbl_speed = QLabel("Sweep Speed (1x - 4x)")
        self.lbl_speed.setStyleSheet("color: #B3B3B3; font-size: 11px;")
        
        self.slider_speed = QSlider(Qt.Horizontal)
        self.slider_speed.setRange(10, 40) # 1.0x to 4.0x
        self.slider_speed.setValue(10)
        self.slider_speed.valueChanged.connect(lambda val: self.immersive_speed_changed.emit(val / 10.0))
        
        self.immersive_layout.addWidget(self.chk_immersive)
        self.immersive_layout.addWidget(self.lbl_speed)
        self.immersive_layout.addWidget(self.slider_speed)
        self.immersive_layout.addStretch()
        
        self.top_panels.addWidget(self.enhance_group)
        self.top_panels.addWidget(self.immersive_group)
        self.layout.addLayout(self.top_panels)
        
        # --- GRAPHIC EQUALIZER ---
        self.group_box = QGroupBox("10-Band Graphic Equalizer")
        self.group_box.setStyleSheet("QGroupBox { color: #E0E0E0; font-weight: bold; }")
        self.grid = QGridLayout(self.group_box)
        
        self.sliders = []
        self.labels_value = []
        self._internal_update = False
        
        slider_style = """
            QSlider::groove:vertical { background: #333333; width: 6px; border-radius: 3px; }
            QSlider::handle:vertical { background: #1DB954; height: 14px; margin: -4px -4px; border-radius: 7px; }
            QSlider::add-page:vertical { background: #1DB954; width: 6px; border-radius: 3px; }
        """
        
        for i, freq in enumerate(EQ_BANDS):
            freq_text = f"{freq} Hz" if freq < 1000 else f"{freq//1000} kHz"
            lbl_freq = QLabel(freq_text)
            lbl_freq.setAlignment(Qt.AlignCenter)
            lbl_freq.setStyleSheet("color: #B3B3B3; font-size: 11px;")
            
            slider = QSlider(Qt.Vertical)
            slider.setRange(-120, 120)
            slider.setValue(0)
            slider.setStyleSheet(slider_style)
            slider.setMinimumHeight(120)
            
            lbl_val = QLabel("0.0 dB")
            lbl_val.setAlignment(Qt.AlignCenter)
            lbl_val.setStyleSheet("color: #E0E0E0; font-family: monospace; font-size: 11px;")
            
            slider.valueChanged.connect(lambda val, idx=i, lbl=lbl_val: self._on_slider_changed(idx, val, lbl))
            
            self.sliders.append(slider)
            self.labels_value.append(lbl_val)
            
            self.grid.addWidget(lbl_val, 0, i, alignment=Qt.AlignBottom | Qt.AlignHCenter)
            self.grid.addWidget(slider, 1, i, alignment=Qt.AlignHCenter)
            self.grid.addWidget(lbl_freq, 2, i, alignment=Qt.AlignTop | Qt.AlignHCenter)
            
        self.layout.addWidget(self.group_box)
        
        # --- PRESETS ---
        self.preset_layout = QHBoxLayout()
        lbl_presets = QLabel("Presets:")
        lbl_presets.setStyleSheet("color: #E0E0E0; font-weight: bold;")
        self.preset_layout.addWidget(lbl_presets)
        
        self.preset_buttons = {}
        for name in PRESETS.keys():
            btn = QPushButton(name)
            btn.setStyleSheet(INACTIVE_PRESET_STYLE)
            btn.clicked.connect(lambda checked, n=name: self.apply_preset(n))
            self.preset_layout.addWidget(btn)
            self.preset_buttons[name] = btn
            
        self.preset_layout.addStretch()
        self.layout.addLayout(self.preset_layout)
        self.current_preset = None
        
    def _on_slider_changed(self, index: int, value: int, label: QLabel):
        db_val = value / 10.0
        sign = "+" if db_val > 0 else ""
        label.setText(f"{sign}{db_val:.1f} dB")
        self.gain_changed.emit(index, db_val)
        
        # If user manually changes a slider, clear the active preset highlight
        if not self._internal_update:
            self._clear_preset_highlight()
            
    def _on_macro_changed(self, name: str, value: int, label: QLabel):
        db_val = value / 10.0
        sign = "+" if db_val > 0 else ""
        label.setText(f"{sign}{db_val:.1f} dB")
        
        # Map macro to bands
        # Bass: 0, 1, 2 (60, 170, 310)
        # Mid: 3, 4, 5 (600, 1k, 3k)
        # Treble: 6, 7, 8, 9 (6k, 12k, 14k, 16k)
        if name == "Bass":
            indices = [0, 1, 2]
        elif name == "Mid":
            indices = [3, 4, 5]
        else:
            indices = [6, 7, 8, 9]
            
        self._internal_update = True
        for i in indices:
            self.sliders[i].setValue(value)
        self._internal_update = False
        self._clear_preset_highlight()
        
    def _clear_preset_highlight(self):
        if self.current_preset and self.current_preset in self.preset_buttons:
            self.preset_buttons[self.current_preset].setStyleSheet(INACTIVE_PRESET_STYLE)
        self.current_preset = None
        
    def apply_preset(self, preset_name: str):
        if preset_name in PRESETS:
            self._clear_preset_highlight()
            
            # Apply highlight
            self.current_preset = preset_name
            self.preset_buttons[preset_name].setStyleSheet(ACTIVE_PRESET_STYLE)
            
            gains = PRESETS[preset_name]
            self._internal_update = True
            for i, gain in enumerate(gains):
                self.sliders[i].setValue(int(gain * 10))
            self._internal_update = False
            
            # Reset macro sliders to 0 so they don't look disconnected
            for slider in self.macro_sliders.values():
                slider.blockSignals(True)
                slider.setValue(0)
                slider.blockSignals(False)
