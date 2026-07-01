import numpy as np

class ImmersivePanner:
    """
    Implements a Spatial Auto-Panner for an "8D Audio" immersive effect.
    
    DSP Concept:
    This is an application of Amplitude Modulation (AM). A Low-Frequency Oscillator (LFO)
    modulates the gain of the Left and Right channels inversely. As the sine wave goes up,
    the sound pans right; as it goes down, it pans left. This creates a rotating spatial
    effect around the listener's head.
    """
    def __init__(self, sample_rate: int):
        self.sample_rate = sample_rate
        self.enabled = False
        
        # LFO phase state
        self.phase = 0.0
        
        # Default sweep frequency (Hz). "8D" usually takes ~8-10 seconds for a full rotation.
        self.frequency = 0.125  
        
    def set_speed(self, speed_multiplier: float):
        """
        Adjust the speed of the 8D panning effect.
        speed_multiplier: e.g. 1.0 (normal), 2.0 (fast "16D")
        """
        self.frequency = 0.125 * speed_multiplier
        
    def process(self, data: np.ndarray) -> np.ndarray:
        """
        Apply the LFO auto-pan to a block of stereo audio.
        
        Args:
            data: Audio chunk of shape [frames, channels].
        Returns:
            Processed audio chunk.
        """
        if not self.enabled or data.ndim < 2 or data.shape[1] < 2:
            return data
            
        frames = data.shape[0]
        
        # Generate time values for this chunk
        t = np.arange(frames) / self.sample_rate
        
        # Calculate LFO (Low-Frequency Oscillator) sine wave
        # Add self.phase so the oscillation continues smoothly across chunks
        lfo = np.sin(2 * np.pi * self.frequency * t + self.phase)
        
        # Update phase for the next chunk
        # Keep phase within [0, 2pi] to prevent floating point precision issues over long playtimes
        self.phase = (self.phase + 2 * np.pi * self.frequency * (frames / self.sample_rate)) % (2 * np.pi)
        
        # Map LFO from [-1.0, 1.0] to pan values [0.0, 1.0]
        # Where 0.0 is full Left, 1.0 is full Right, 0.5 is Center
        pan = (lfo + 1.0) / 2.0
        
        # Constant-power panning law
        # Using sqrt(pan) and sqrt(1-pan) keeps the perceived total loudness constant.
        gain_left = np.sqrt(1.0 - pan)
        gain_right = np.sqrt(pan)
        
        output = np.zeros_like(data)
        
        # Apply the modulation
        output[:, 0] = data[:, 0] * gain_left
        output[:, 1] = data[:, 1] * gain_right
        
        return output
