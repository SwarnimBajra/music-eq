import numpy as np
import pyqtgraph as pg
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt

from ..utils.constants import SAMPLE_RATE
from ..utils.helpers import amplitude_to_db

class PlotsWidget(QWidget):
    """
    Widget containing the time-domain waveform and frequency-domain FFT plots.
    Uses pyqtgraph for high-performance real-time rendering.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        # Configure pyqtgraph global options (Dark Theme)
        pg.setConfigOption('background', '#121212')
        pg.setConfigOption('foreground', '#E0E0E0')
        pg.setConfigOptions(antialias=True)
        
        # 1. Waveform Plot
        self.wave_plot = pg.PlotWidget(title="Time-Domain Waveform")
        self.wave_plot.setLabel('left', 'Amplitude')
        self.wave_plot.setLabel('bottom', 'Time', units='s')
        self.wave_plot.setYRange(-1.0, 1.0)
        self.wave_plot.showGrid(x=True, y=True, alpha=0.3)
        self.wave_plot.setMouseEnabled(x=True, y=False) # Allow zooming on X axis
        
        # The line representing the audio signal
        self.wave_curve = self.wave_plot.plot(pen=pg.mkPen('#1DB954', width=2)) # Spotify Green
        
        # 2. Spectrum Plot (FFT)
        self.fft_plot = pg.PlotWidget(title="Frequency-Domain Spectrum (FFT)")
        self.fft_plot.setLabel('left', 'Magnitude', units='dB')
        self.fft_plot.setLabel('bottom', 'Frequency', units='Hz')
        self.fft_plot.setLogMode(x=True, y=False) # Logarithmic frequency scale (standard for audio)
        self.fft_plot.setYRange(-100, 20)
        # Assuming sample rate is 44100, Nyquist is 22050
        self.fft_plot.setXRange(np.log10(20), np.log10(22050))
        self.fft_plot.showGrid(x=True, y=True, alpha=0.3)
        self.fft_plot.setMouseEnabled(x=False, y=False)
        
        # Fill under the spectrum curve for better aesthetics
        self.fft_curve = self.fft_plot.plot(pen=pg.mkPen('#FF0050', width=2), fillLevel=-100, brush=(255, 0, 80, 50))
        
        self.layout.addWidget(self.wave_plot)
        self.layout.addWidget(self.fft_plot)
        
    def update_plots(self, waveform: np.ndarray, fft_magnitude: np.ndarray):
        """
        Update the plots with new data.
        
        Args:
            waveform: Time-domain block of audio.
            fft_magnitude: Magnitude spectrum from FFT.
        """
        # Time axis for waveform (relative to chunk size)
        # For a more robust cursor, we'd plot the entire waveform and move a vertical line,
        # but displaying the rolling real-time chunk is standard for oscilloscopes.
        t = np.linspace(0, len(waveform) / SAMPLE_RATE, len(waveform))
        self.wave_curve.setData(t, waveform)
        
        # Convert magnitude to decibels for visualization
        fft_db = amplitude_to_db(fft_magnitude)
        
        # Frequencies axis
        # Note: fft_magnitude length is chunk_size // 2 + 1
        freqs = np.linspace(0, SAMPLE_RATE / 2, len(fft_db))
        
        # Avoid log(0) when plotting
        freqs[0] = 1e-10 
        
        self.fft_curve.setData(freqs, fft_db)
        
    def set_full_waveform(self, full_data: np.ndarray, duration: float):
        """
        Optional: Load full waveform for static display with a moving cursor.
        Since we requested real-time rolling updates above, this is an alternative.
        We'll stick to the real-time oscilloscope view for simplicity and performance.
        """
        pass
