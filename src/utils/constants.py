"""
Constants used throughout the Music Equalizer application.
"""

# Audio Constants
SAMPLE_RATE = 44100  # Default sampling rate for CD-quality audio (Hz)
CHUNK_SIZE = 2048    # Number of frames per chunk for real-time processing
CHANNELS = 2         # Stereo

# Equalizer Bands (Center Frequencies in Hz)
# We will use 10 bands as specified: 60, 170, 310, 600, 1k, 3k, 6k, 12k, 14k, 16k
EQ_BANDS = [60, 170, 310, 600, 1000, 3000, 6000, 12000, 14000, 16000]

# DSP Filters Constants
FILTER_ORDER = 4     # 4th order Butterworth filters for decent roll-off

# GUI Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
UPDATE_INTERVAL_MS = 30  # ~33 fps for GUI updates

# Presets
# Dictionary containing presets with gains (in dB) for each of the 10 bands.
PRESETS = {
    "Flat": [0.0] * 10,
    "Pop": [-2.0, -1.0, 0.0, 2.0, 3.0, 3.0, 1.0, 0.0, -1.0, -2.0],
    "Heavy Metal": [4.0, 5.0, 3.0, -1.0, -2.0, 0.0, 3.0, 5.0, 4.0, 3.0],
    "Jazz": [3.0, 2.0, 1.0, 2.0, -1.0, -2.0, 0.0, 2.0, 3.0, 4.0],
    "Electronic": [6.0, 5.0, 0.0, -2.0, -1.0, 2.0, 4.0, 5.0, 6.0, 6.0],
    "Bass Boost": [6.0, 5.0, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "Treble Boost": [0.0, 0.0, 0.0, 0.0, 0.0, 2.0, 4.0, 5.0, 6.0, 6.0],
    "Vocal": [-2.0, -1.0, 0.0, 3.0, 4.0, 4.0, 2.0, 0.0, -1.0, -2.0],
    "Classical": [3.0, 2.0, 0.0, 0.0, 0.0, 0.0, 1.0, 2.0, 3.0, 4.0],
    "Rock": [5.0, 4.0, 2.0, -1.0, -2.0, -1.0, 2.0, 4.0, 5.0, 5.0]
}
