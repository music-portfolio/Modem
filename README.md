# Bell 103 FSK Audio Decoder

## What Was Done
This project implements a software-based demodulator for the Bell 103 modem protocol. It decodes text messages transmitted as audio Frequency Shift Keying (FSK) signals over a simulated Plain Old Telephone System (POTS) channel. 

Key technical accomplishments include:
* **Vectorized DSP Correlation:** Translated the discrete math formulas for In-phase (I) and Quadrature (Q) components into vectorized `numpy.dot()` operations. This calculates the signal power for candidate frequencies (2025 Hz Space and 2225 Hz Mark) across 160-sample blocks efficiently without slow `for` loops.
* **Integer Overflow Prevention:** Converted the raw 16-bit PCM integer samples from the WAV file into normalized 32-bit floats (`[-1.0, 1.0]`) prior to squaring and summing, avoiding critical data corruption.
* **8N1 Frame Extraction:** Sequenced the bitstream into 10-bit frames (1 start bit, 8 data bits, 1 stop bit).
* **Bitwise ASCII Reconstruction:** Implemented a Least-Significant-Bit (LSB) first reconstruction algorithm to assemble the 8 data bits back into integers and cast them back to their original ASCII text characters.
* **File I/O Automation:** Built standard read/write capabilities to ingest `message.wav` and output the decoded string cleanly to `message.txt`.

## How It Went
The implementation was highly successful and bridged theoretical Signal Processing concepts with practical code. 

* **Performance:** By utilizing precomputed sine and cosine reference arrays (local oscillators) and `numpy` matrix multiplication, the script processes thousands of audio samples nearly instantaneously.
* **Accuracy:** The dot product correlation strategy successfully established a strong separation of power levels between Mark and Space frequencies, eliminating ambiguity in the binary decision threshold.
* **Assumptions holding true:** The assignment constraints—namely that the first sample corresponds exactly to the first start bit and there is no clock drift—allowed for a rigidly synchronized extraction (1600 samples per byte) without needing complex synchronization tracking.

## What Is Still To Be Done
While the current decoder works perfectly for the idealized assignment conditions, several enhancements would be required to make it a robust, production-ready modem:

1.  **Dynamic Bit Synchronization (Clock Recovery):** Currently, the decoder relies on the "perfect alignment" of the audio file (the first sample is the exact start of the first bit). Real-world audio has lead-in silence and clock drift. We need to implement an edge-detector or Phase-Locked Loop (PLL) to sync to the start bits dynamically.
2.  **Windowing Functions:** Applying a windowing function (such as a Hamming, Hanning, or trapezoidal window) to our 160-sample blocks before the correlation dot-product. This would suppress spectral leakage at the block boundaries, which is crucial if the signal-to-noise ratio (SNR) drops.
3.  **Bandpass Filtering & Full Duplex Support:** Right now, the signal is unfiltered and assumes only the Answer frequencies (2025/2225 Hz) are present. To handle a true full-duplex recording, we would need to implement bandpass filters to isolate the Answer and Originate frequency bands before running the correlators.
4.  **Parity & Error Checking:** The current model simply discards the start and stop framing bits. Adding parity validation or strict framing error warnings (if the stop bit isn't exactly `1`) would help identify corrupted bytes dynamically.