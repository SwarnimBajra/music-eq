import numpy as np

class FFTAnalyzer:
    """
    A class to perform Real-Time Fast Fourier Transform (FFT) analysis.
    
    DSP Concept:
    The FFT is an efficient algorithm to compute the Discrete Fourier Transform (DFT).
    It transforms a time-domain signal into its frequency-domain representation, 
    revealing the magnitude and phase of its constituent frequencies.
    """
    def __init__(self, sample_rate: int, chunk_size: int):
        """
        Initialize the FFT Analyzer.
        
        Args:
            sample_rate: The sampling rate of the audio (e.g., 44100 Hz).
            chunk_size: The number of samples per block (e.g., 2048).
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        
        # We use rfftfreq since audio is a real-valued signal.
        # This returns the non-negative frequency bins up to the Nyquist frequency.
        self.frequencies = np.fft.rfftfreq(self.chunk_size, d=1.0/self.sample_rate)
        
        # Window function:
        # We apply a Hann window to the time-domain signal before FFT.
        # DSP Concept: Spectral Leakage. Because our chunk represents a finite 
        # slice of the signal, abrupt truncation at the edges acts like a rectangular 
        # window, creating false high-frequency artifacts (leakage). The Hann window 
        # tapers the edges smoothly to zero, mitigating this effect.
        self.window = np.hanning(self.chunk_size)
        
    def compute_magnitude_spectrum(self, data: np.ndarray) -> np.ndarray:
        """
        Compute the magnitude spectrum of an audio chunk.
        
        Args:
            data: Time-domain audio block (1D array or 2D [frames, channels]).
            
        Returns:
            Magnitude spectrum (1D array corresponding to self.frequencies).
        """
        if len(data) != self.chunk_size:
            # Pad with zeros if the chunk is too small (e.g., end of file)
            # This is known as Zero-Padding, which interpolates the frequency bins
            # but doesn't increase actual spectral resolution.
            pad_width = self.chunk_size - len(data)
            if data.ndim == 2:
                data = np.pad(data, ((0, pad_width), (0, 0)), mode='constant')
            else:
                data = np.pad(data, (0, pad_width), mode='constant')
                
        # If stereo, average the channels to compute a single spectrum
        if data.ndim == 2 and data.shape[1] > 1:
            mono_data = np.mean(data, axis=1)
        else:
            mono_data = data.flatten()
            
        # 1. Apply the window function
        windowed_data = mono_data * self.window
        
        # 2. Compute the real Fast Fourier Transform (rfft)
        # rfft exploits the Hermitian symmetry of the DFT of real signals,
        # computing only the positive frequencies and saving ~50% computation.
        complex_spectrum = np.fft.rfft(windowed_data)
        
        # 3. Calculate magnitude (absolute value of complex numbers)
        # Magnitude = sqrt(real^2 + imag^2)
        magnitude = np.abs(complex_spectrum)
        
        # 4. Normalize the magnitude
        # We divide by (chunk_size / 2) to get true amplitude. 
        # For a sine wave of amplitude A, this scaling ensures the peak is A.
        magnitude = magnitude / (self.chunk_size / 2.0)
        
        return magnitude
