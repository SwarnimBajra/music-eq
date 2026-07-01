import numpy as np
import scipy.signal as signal

class AudioFilter:
    """
    A class to represent a digital bandpass audio filter.
    
    DSP Concept:
    Digital filters alter the frequency content of a signal.
    A Butterworth filter is chosen because it has a maximally flat frequency response 
    in the passband, avoiding ripple which could distort the audio.
    
    We use Second-Order Sections (SOS) instead of standard numerator/denominator (b,a) 
    coefficients because SOS is much more numerically stable for high-order digital filters,
    preventing quantization errors that lead to instability (blowing up).
    """
    def __init__(self, center_freq: float, sample_rate: float, q_factor: float = 1.414, order: int = 4):
        """
        Initialize the bandpass filter.
        
        Args:
            center_freq: Center frequency in Hz.
            sample_rate: Sampling frequency in Hz.
            q_factor: Quality factor (controls bandwidth).
            order: Order of the Butterworth filter.
        """
        self.center_freq = center_freq
        self.sample_rate = sample_rate
        self.q_factor = q_factor
        self.order = order
        
        # Nyquist frequency is half the sampling rate.
        # According to the Nyquist-Shannon sampling theorem, a discrete system can 
        # only represent frequencies up to the Nyquist frequency.
        nyquist = 0.5 * sample_rate
        
        # Calculate bandwidth based on center frequency and Q factor
        bandwidth = center_freq / q_factor
        
        # Calculate low and high cutoff frequencies for the bandpass filter
        low_cutoff = center_freq - (bandwidth / 2.0)
        high_cutoff = center_freq + (bandwidth / 2.0)
        
        # Ensure cutoffs are within valid range (0 < f < Nyquist)
        low_cutoff = max(20.0, low_cutoff) # Don't go below 20 Hz
        high_cutoff = min(nyquist - 1.0, high_cutoff)
        
        # Normalize frequencies (0.0 to 1.0, where 1.0 is Nyquist)
        low = low_cutoff / nyquist
        high = high_cutoff / nyquist
        
        # Generate Second-Order Sections (SOS) for the Butterworth bandpass filter
        self.sos = signal.butter(N=self.order, Wn=[low, high], btype='bandpass', output='sos')

    def process(self, data: np.ndarray) -> np.ndarray:
        """
        Apply the digital filter to the incoming audio data.
        
        DSP Concept:
        Filtering is achieved by convolving the input signal with the filter's impulse response.
        In the time domain using SOS, this is done via a cascade of biquad filters.
        
        Args:
            data: 1D or 2D numpy array containing audio samples.
                  If 2D, columns are assumed to be channels.
                  
        Returns:
            Filtered audio data as a numpy array.
        """
        # sosfilt applies a linear digital filter using second-order sections.
        # We specify axis=0 to filter along the time dimension for each channel independently.
        filtered_data = signal.sosfilt(self.sos, data, axis=0)
        return filtered_data
        
    def get_frequency_response(self, num_points: int = 512):
        """
        Compute the frequency response of the filter.
        
        DSP Concept:
        The frequency response H(e^jw) shows how the filter affects the magnitude and phase
        of different frequency components.
        
        Returns:
            frequencies (Hz), magnitude response (dB)
        """
        # sosfreqz computes the frequency response for an SOS filter.
        w, h = signal.sosfreqz(self.sos, worN=num_points, fs=self.sample_rate)
        
        # Convert complex response to magnitude in dB
        magnitude_db = 20 * np.log10(np.maximum(np.abs(h), 1e-10))
        return w, magnitude_db
