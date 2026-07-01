import os
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QFileDialog, QMessageBox
from PySide6.QtCore import Qt

from .plots import PlotsWidget
from .controls import TransportControls, EqualizerControls
from ..audio.loader import AudioLoader
from ..audio.player import AudioPlayer
from ..dsp.audio_processing import process_offline, save_audio
from ..utils.constants import WINDOW_WIDTH, WINDOW_HEIGHT

class MainWindow(QMainWindow):
    """
    Main Application Window for the Music Equalizer.
    Orchestrates the UI components and DSP backend.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Music Equalizer with FFT Spectrum Analyzer")
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Dark Theme Background for Main Window
        self.setStyleSheet("QMainWindow { background-color: #121212; } QWidget { background-color: #121212; }")
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        # Initialize Audio Player (Backend)
        self.player = AudioPlayer()
        self.player.update_plots.connect(self._on_update_plots)
        self.player.time_updated.connect(self._on_time_updated)
        self.player.playback_stopped.connect(self._on_playback_stopped)
        
        # 1. Transport Controls (Top)
        self.transport = TransportControls()
        self.transport.on_load_clicked.connect(self._load_audio_file)
        self.transport.on_play_clicked.connect(self.player.play)
        self.transport.on_pause_clicked.connect(self.player.pause)
        self.transport.on_stop_clicked.connect(self.player.stop)
        self.transport.on_save_clicked.connect(self._save_processed_audio)
        self.transport.on_seek.connect(self.player.seek)
        
        # 2. Plots (Center)
        self.plots = PlotsWidget()
        
        # 3. Equalizer Controls (Bottom)
        self.equalizer_ui = EqualizerControls()
        self.equalizer_ui.gain_changed.connect(self.player.equalizer.set_gain_db)
        
        # Connect immersive controls
        self.equalizer_ui.immersive_toggled.connect(self._on_immersive_toggled)
        self.equalizer_ui.immersive_speed_changed.connect(self.player.immersive_panner.set_speed)
        
        # Add to main layout
        self.layout.addWidget(self.transport)
        self.layout.addWidget(self.plots, stretch=1)
        self.layout.addWidget(self.equalizer_ui)
        
        self.current_audio_path = None
        self.original_audio_data = None
        
    def _load_audio_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Audio File", "", "Audio Files (*.wav *.mp3)"
        )
        if file_path:
            try:
                # Load audio data using AudioLoader
                data, sr = AudioLoader.load_audio(file_path, self.player.sample_rate)
                self.original_audio_data = data
                self.current_audio_path = file_path
                
                # Pass data to player
                self.player.load_audio(data)
                
                # Update UI
                self.setWindowTitle(f"Music Equalizer - {os.path.basename(file_path)}")
                self.transport.update_time(0.0, self.player.get_duration())
                
            except Exception as e:
                QMessageBox.critical(self, "Error Loading Audio", f"Could not load audio file:\n{str(e)}")

    def _save_processed_audio(self):
        if self.original_audio_data is None:
            QMessageBox.warning(self, "No Audio", "Please load an audio file first.")
            return
            
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Processed Audio", "", "WAV Files (*.wav)"
        )
        if save_path:
            try:
                # To save the audio with current EQ settings, we process the whole file offline
                # DSP Concept: We run the same filter bank used for real-time playback
                # over the entire array and save it.
                processed_data = process_offline(
                    input_data=self.original_audio_data,
                    sample_rate=self.player.sample_rate,
                    process_callback=self.player.equalizer.process
                )
                
                save_audio(save_path, processed_data, self.player.sample_rate)
                QMessageBox.information(self, "Success", "Processed audio saved successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error Saving Audio", f"Could not save audio file:\n{str(e)}")

    def _on_update_plots(self, waveform, fft_mag):
        self.plots.update_plots(waveform, fft_mag)
        
    def _on_time_updated(self, current_time):
        self.transport.update_time(current_time, self.player.get_duration())
        
    def _on_immersive_toggled(self, enabled: bool):
        self.player.immersive_panner.enabled = enabled
        
    def _on_playback_stopped(self):
        # Reset visual waveform to 0 when stopped
        pass
        
    def closeEvent(self, event):
        """Ensure audio stream is closed when window closes."""
        self.player.stop()
        super().closeEvent(event)
