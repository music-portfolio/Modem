import numpy as np
from scipy.io import wavfile
import sys

def decode_bell_103(filename):

    FS = 48000           # Sample rate in Hz
    BAUD = 300           # Bits per second
    N = FS // BAUD       # Samples per bit (160)
    
    F_SPACE = 2025       # Frequency for 0 (Space)
    F_MARK = 2225        # Frequency for 1 (Mark)
    
    BITS_PER_FRAME = 10  # 1 Start + 8 Data + 1 Stop
    FRAME_SAMPLES = BITS_PER_FRAME * N # 1600 samples per byte

    try:
        fs, samples = wavfile.read(filename)
    except FileNotFoundError:
        print(f"Error: Could not find '{filename}'. Ensure it is in the same directory.")
        return None

    if fs != FS:
        print(f"Warning: Expected sample rate {FS} Hz, but got {fs} Hz")

    if samples.dtype == np.int16:
        samples = samples.astype(np.float32) / 32768.0
    else:
        samples = samples.astype(np.float32)

    n_arr = np.arange(N)
    
    cos_0 = np.cos(2 * np.pi * F_SPACE * n_arr / FS)
    sin_0 = np.sin(2 * np.pi * F_SPACE * n_arr / FS)
    
    cos_1 = np.cos(2 * np.pi * F_MARK * n_arr / FS)
    sin_1 = np.sin(2 * np.pi * F_MARK * n_arr / FS)

    decoded_message = ""

    for i in range(0, len(samples) - FRAME_SAMPLES + 1, FRAME_SAMPLES):
        frame = samples[i : i + FRAME_SAMPLES]
        bits = []

        for b in range(BITS_PER_FRAME):
            chunk = frame[b * N : (b + 1) * N]

            I_0 = np.dot(chunk, cos_0)
            Q_0 = np.dot(chunk, sin_0)
            P_0 = I_0**2 + Q_0**2

            I_1 = np.dot(chunk, cos_1)
            Q_1 = np.dot(chunk, sin_1)
            P_1 = I_1**2 + Q_1**2

            bit = 0 if P_0 > P_1 else 1
            bits.append(bit)

        start_bit = bits[0]
        data_bits = bits[1:9]
        stop_bit = bits[9]

        if start_bit != 0 or stop_bit != 1:
            pass

        char_val = 0
        for bit_idx, bit_val in enumerate(data_bits):
            char_val |= (bit_val << bit_idx)
        
        decoded_message += chr(char_val)

    return decoded_message

if __name__ == "__main__":
    message = decode_bell_103("message.wav")
    
    if message:
        print("Decoded Message: ")
        print(message)
        
        with open("message.txt", "w", encoding="utf-8") as f:
            f.write(message)
        print("Message successfully saved to 'message.txt'.")