# Music Equalizer with FFT Spectrum Analyzer

This project is an undergraduate Digital Signal Processing (DSP) mini-project. It is a desktop application that demonstrates real-time audio processing, frequency-domain analysis, and multi-band equalization.

## Features
- **Load Audio**: Load `.wav` and `.mp3` files.
- **Playback Controls**: Play, Pause, Stop.
- **Real-Time Visualizations**:
  - Time-domain waveform (Amplitude vs. Time).
  - Frequency-domain spectrum using Fast Fourier Transform (Magnitude vs. Frequency in dB).
- **10-Band Graphic Equalizer**: Independent gain control (-12 dB to +12 dB) for 10 frequency bands (60 Hz to 16 kHz).
- **Presets**: Flat, Bass Boost, Treble Boost, Vocal, Classical, Rock.
- **Save Audio**: Export the processed (equalized) audio back to a `.wav` file.

## DSP Concepts Demonstrated

### 1. Sampling and the Nyquist Theorem
Audio files are loaded and processed digitally. The application handles the sampling rate (typically 44.1 kHz). According to the **Nyquist-Shannon Sampling Theorem**, this allows the system to accurately represent audio frequencies up to half the sampling rate (the Nyquist frequency, ~22.05 kHz). If an audio file has a different sampling rate, it is resampled using `librosa`.

### 2. Digital Filtering (Bandpass Filters)
The equalizer is implemented using a bank of parallel **Butterworth bandpass filters**. 
- **Why Butterworth?** It provides a maximally flat frequency response in the passband, ensuring that the audio is not distorted by ripples.
- **Implementation**: We use Infinite Impulse Response (IIR) filters implemented via **Second-Order Sections (SOS)** (`scipy.signal.butter` with `output='sos'`). SOS cascading is crucial for numerical stability in higher-order filters, preventing quantization noise from causing instability.

### 3. Superposition and Gain Adjustment
The audio signal is passed through each of the 10 bandpass filters independently. The output of each filter is multiplied by a linear gain factor (converted from the user's decibel slider input: `10^(dB/20)`). The scaled signals are then summed together (principle of superposition) to reconstruct the equalized signal.

### 4. Fast Fourier Transform (FFT)
The real-time spectrum analyzer uses the FFT algorithm (`numpy.fft.rfft`) to efficiently compute the Discrete Fourier Transform (DFT) of audio chunks.
- **Windowing**: A Hann window (`np.hanning`) is applied to the time-domain signal before the FFT to mitigate **spectral leakage** caused by the abrupt boundaries of the audio chunks.
- **Magnitude Spectrum**: The complex output of the FFT is converted to a magnitude spectrum and scaled to Decibels (dB) for visualization, mimicking human hearing perception.

### 5. Offline vs. Real-Time Processing
- **Real-Time**: During playback, `sounddevice` requests audio blocks. These blocks are passed through the filter bank and sent to the audio hardware, with the processed blocks simultaneously sent to the GUI for visualization.
- **Offline**: When saving, the entire audio file is processed block-by-block using the same filter bank to generate a new `.wav` file.

## Installation and Running

This project uses `uv` for dependency management.

1. **Install Dependencies**:
   ```bash
   uv sync
   ```
   Or if using standard pip:
   ```bash
   pip install PySide6 pyqtgraph sounddevice soundfile pydub scipy numpy librosa
   ```

2. **Run the Application**:
   ```bash
   uv run main.py
   ```
   Or using standard python:
   ```bash
   python main.py
   ```

## Architecture
- `src/dsp/`: Core DSP algorithms (Filters, Equalizer, FFT).
- `src/audio/`: Audio file loading and real-time streaming.
- `src/gui/`: PySide6 and pyqtgraph user interface components.
- `src/utils/`: Constants and helper functions.
