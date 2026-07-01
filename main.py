import sys
from PySide6.QtWidgets import QApplication
# pyrefly: ignore [missing-import]
from src.gui.main_window import MainWindow

def main():
    """
    Entry point for the Music Equalizer with FFT Spectrum Analyzer.
    """
    # Create the Qt Application
    app = QApplication(sys.argv)
    
    # Instantiate and show the main window
    window = MainWindow()
    window.show()
    
    # Start the event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
