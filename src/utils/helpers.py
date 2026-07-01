import numpy as np

def amplitude_to_db(amplitude: np.ndarray, ref: float = 1.0, amin: float = 1e-10) -> np.ndarray:
    """
    Convert an amplitude spectrum to a decibel (dB) scale.
    
    DSP Concept:
    The decibel is a logarithmic unit used to express the ratio of two values of a physical quantity, 
    often power or intensity. In audio, it closely matches human perception of loudness.
    
    Formula: 
    dB = 20 * log10(amplitude / ref)
    
    Args:
        amplitude: Input numpy array (magnitude spectrum).
        ref: Reference amplitude for 0 dB.
        amin: Minimum amplitude to avoid log10(0).
        
    Returns:
        Numpy array of values in dB.
    """
    # Ensure amplitude is at least amin to prevent -inf log values
    amplitude = np.maximum(amplitude, amin)
    db = 20.0 * np.log10(amplitude / ref)
    return db

def format_time(seconds: float) -> str:
    """
    Format time in seconds to mm:ss format.
    
    Args:
        seconds: Time in seconds.
        
    Returns:
        Formatted string MM:SS.
    """
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m:02d}:{s:02d}"
