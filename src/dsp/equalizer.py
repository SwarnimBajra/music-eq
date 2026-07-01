import numpy as np
from typing import List, Dict
from .filters import AudioFilter
from ..utils.constants import EQ_BANDS, FILTER_ORDER, SAMPLE_RATE

class Equalizer:
    """
    A multi-band digital equalizer.
    
    DSP Concept:
    An equalizer adjusts the balance between frequency components within an electronic signal.
    This implementation uses a parallel bank of bandpass filters.
    The input signal is copied and passed through each filter independently.
    The output of each filter is multiplied by a linear gain factor (converted from dB),
    and then all the filtered and scaled signals are summed together (superposition)
    to reconstruct the final equalized signal.
    """
    def __init__(self, sample_rate: int = SAMPLE_RATE):
        """
        Initialize the Equalizer with a bank of bandpass filters.
        
        Args:
            sample_rate: The sampling rate of the audio to be processed.
        """
        self.sample_rate = sample_rate
        self.bands = EQ_BANDS
        self.filters: List[AudioFilter] = []
        
        # Linear gain factors for each band
        # Initialize to 1.0 (0 dB, no change)
        self.gains_linear = [1.0] * len(self.bands)
        
        # Create a bandpass filter for each specified center frequency
        for freq in self.bands:
            # We use a Q-factor of 1.414 (which is typical for musical EQ to provide ~1 octave bandwidth)
            filt = AudioFilter(center_freq=freq, sample_rate=sample_rate, q_factor=1.414, order=FILTER_ORDER)
            self.filters.append(filt)
            
    def set_gain_db(self, band_index: int, gain_db: float):
        """
        Set the gain for a specific band in decibels.
        
        DSP Concept:
        Gain represents an amplification (if > 0 dB) or attenuation (if < 0 dB).
        Linear gain is calculated from dB using: 10^(dB/20)
        
        Args:
            band_index: Index of the frequency band.
            gain_db: Gain to apply, in dB.
        """
        if 0 <= band_index < len(self.bands):
            # Convert dB to linear scale for direct multiplication
            linear_gain = 10.0 ** (gain_db / 20.0)
            self.gains_linear[band_index] = linear_gain
            
    def set_all_gains_db(self, gains_db: List[float]):
        """
        Set all gains at once (e.g., from a preset).
        """
        if len(gains_db) == len(self.bands):
            for i, gain in enumerate(gains_db):
                self.set_gain_db(i, gain)
                
    def process(self, data: np.ndarray) -> np.ndarray:
        """
        Apply equalization to a block of audio data.
        
        Args:
            data: NumPy array of audio samples (shape: [frames, channels] or [frames]).
            
        Returns:
            Equalized audio data of the same shape.
        """
        # If the input is completely empty, just return it
        if data.size == 0:
            return data
            
        # Initialize an accumulator array of zeros with the same shape and type
        output = np.zeros_like(data, dtype=np.float32)
        
        # Process through each filter in parallel and accumulate the scaled results
        for filt, gain in zip(self.filters, self.gains_linear):
            # Pass data through the bandpass filter
            band_output = filt.process(data)
            
            # Scale by the band's gain and add to the output
            output += band_output * gain
            
        # Optional: Add a subtle overall normalization/limiting to prevent hard clipping,
        # but for an educational DSP project, it's often better to let the user see/hear 
        # the true effect (even if it clips due to excessive gain).
        return output
