import numpy as np
import soundfile as sf
from typing import Callable

def process_offline(input_data: np.ndarray, sample_rate: int, process_callback: Callable[[np.ndarray], np.ndarray], chunk_size: int = 4096) -> np.ndarray:
    """
    Process an entire audio array block by block using a DSP callback (like our Equalizer).
    
    Args:
        input_data: Full audio array to process (shape: [frames, channels]).
        sample_rate: Sampling rate in Hz.
        process_callback: A function that takes a block of audio and returns a processed block.
        chunk_size: Size of blocks to process at a time.
        
    Returns:
        Processed audio array.
    """
    total_frames = input_data.shape[0]
    output_data = np.zeros_like(input_data, dtype=np.float32)
    
    # Process in chunks to mimic real-time processing and avoid large memory spikes
    for i in range(0, total_frames, chunk_size):
        end = min(i + chunk_size, total_frames)
        chunk = input_data[i:end]
        
        # Apply the DSP processing (e.g., Equalizer filter bank)
        processed_chunk = process_callback(chunk)
        
        output_data[i:end] = processed_chunk
        
    return output_data

def save_audio(file_path: str, data: np.ndarray, sample_rate: int):
    """
    Save processed audio to a WAV file.
    
    Args:
        file_path: Destination path (e.g., 'output.wav').
        data: Audio data to save.
        sample_rate: Sampling rate of the audio.
    """
    # Ensure data is within typical float range [-1.0, 1.0] before saving.
    # DSP Concept: Clipping. If the equalizer applies too much gain, 
    # the signal can exceed the maximum representable amplitude in the PCM format, 
    # leading to harsh harmonic distortion (clipping). We clip here to prevent wrap-around.
    safe_data = np.clip(data, -1.0, 1.0)
    sf.write(file_path, safe_data, sample_rate)
