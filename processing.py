import numpy as np
import scipy.signal as signal

def generate_synthetic_ecg(fs, dur, extra_noise=0):
    t = np.arange(0, dur, 1/fs)
    N = len(t)
    bp = int(round(fs * 60 / 75))
    tp = np.arange(0, bp) / fs

    def G(t0, a, s):
        return a * np.exp(-((tp - t0)**2) / (2 * s**2))

    tmpl = G(-.08, .25, .025) + G(0, -.10, .020) + G(.02, 1.6, .010) + \
           G(.04, -.20, .015) + G(.10, .35, .030)

    ecg_c = np.zeros(N)
    for k in range(N // bp + 1):
        idx = np.arange(k * bp, (k + 1) * bp)
        valid = idx < N
        idx = idx[valid]
        ecg_c[idx] += tmpl[:len(idx)]

    np.random.seed(42)
    ecg = ecg_c * 200 + 80 * np.sin(2 * np.pi * 0.25 * t) + 50 * np.sin(2 * np.pi * 50 * t) + \
          15 * np.random.randn(N) + extra_noise * np.sin(2 * np.pi * 2.3 * t)
          
    # MATLAB code divides synthetic_ecg by 200
    ecg = ecg / 200.0
    
    return ecg, t

def process_signal(sig, fs):
    # Remove DC offset
    sig = sig - np.mean(sig)
    
    # Filter 1: FIR High-Pass (0.5 Hz) - Hamming window, order 300
    # scipy.signal.firwin uses numtaps = order + 1
    b_hp = signal.firwin(301, 0.5/(fs/2), pass_zero=False, window='hamming')
    a_hp = [1.0]

    # Filter 2: IIR Notch at 50 Hz (Q=100)
    b_not, a_not = signal.iirnotch(50, 100, fs)

    # Filter 3: IIR Butterworth Low-Pass (100 Hz, order 8)
    b_lp, a_lp = signal.butter(8, 100/(fs/2), btype='low')
    
    # Sequential zero-phase filtering (filtfilt)
    s1 = signal.filtfilt(b_hp, a_hp, sig)
    s2 = signal.filtfilt(b_not, a_not, s1)
    s3 = signal.filtfilt(b_lp, a_lp, s2)
    
    # Discard first and last 2 seconds
    discard_samples = int(fs * 2)
    safe_zone = slice(discard_samples, len(sig) - discard_samples)
    
    # SNR Calculation
    nfft = 1024
    fw_raw, P_raw = signal.welch(sig[safe_zone], fs, window='hann', nperseg=nfft, noverlap=nfft//2)
    fw_cln, P_cln = signal.welch(s3[safe_zone], fs, window='hann', nperseg=nfft, noverlap=nfft//2)
    
    df = fw_raw[1] - fw_raw[0]
    
    def band_power(P, fw, f_lo, f_hi):
        idx = (fw >= f_lo) & (fw <= f_hi)
        return np.sum(P[idx]) * df
        
    P_sig_raw = band_power(P_raw, fw_raw, 0.5, 100)
    P_sig_cln = band_power(P_cln, fw_cln, 0.5, 100)
    
    P_bw_raw = band_power(P_raw, fw_raw, 0, 0.5)
    P_bw_cln = band_power(P_cln, fw_cln, 0, 0.5)
    
    P_pl_raw = band_power(P_raw, fw_raw, 49.5, 50.5)
    P_pl_cln = band_power(P_cln, fw_cln, 49.5, 50.5)
    
    P_emg_raw = band_power(P_raw, fw_raw, 120, 150)
    P_emg_cln = band_power(P_cln, fw_cln, 120, 150)
    
    P_noise_raw = P_bw_raw + P_pl_raw + P_emg_raw
    P_noise_cln = P_bw_cln + P_pl_cln + P_emg_cln
    
    SNR_raw = float(10 * np.log10(P_sig_raw / P_noise_raw))
    SNR_cln = float(10 * np.log10(P_sig_cln / P_noise_cln))
    SNR_imp = SNR_cln - SNR_raw
    
    eps = np.finfo(float).eps
    NR_bw = float(10 * np.log10(P_bw_raw / (P_bw_cln + eps)))
    NR_pl = float(10 * np.log10(P_pl_raw / (P_pl_cln + eps)))
    NR_emg = float(10 * np.log10(P_emg_raw / (P_emg_cln + eps)))
    
    # PSD for plotting (MATLAB uses nperseg=512, noverlap=256)
    fw_plot, P_raw_plot = signal.welch(sig, fs, window='hann', nperseg=512, noverlap=256)
    _, P_cln_plot = signal.welch(s3, fs, window='hann', nperseg=512, noverlap=256)
    
    # To save bandwidth and avoid JSON size limits, we can round values to 4 decimals
    return {
        'filtered_sig': np.round(s3, 4).tolist(),
        'metrics': {
            'SNR_raw': round(SNR_raw, 2),
            'SNR_cln': round(SNR_cln, 2),
            'SNR_imp': round(SNR_imp, 2),
            'NR_bw': round(NR_bw, 1),
            'NR_pl': round(NR_pl, 1),
            'NR_emg': round(NR_emg, 1)
        },
        'psd': {
            'fw': np.round(fw_plot, 2).tolist(),
            'P_raw_db': np.round(10 * np.log10(P_raw_plot + eps), 2).tolist(),
            'P_cln_db': np.round(10 * np.log10(P_cln_plot + eps), 2).tolist()
        }
    }
