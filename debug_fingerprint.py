#!/usr/bin/env python3
"""
Debug script to compare fingerprints of audio files
Usage: python debug_fingerprint.py <audio_file_1> <audio_file_2>
"""

import sys
import librosa
import numpy as np
import hashlib

# Force unbuffered output for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def generate_fingerprint(audio_path, label):
    """Generate fingerprint and show debug info"""
    print(f"\n{'='*60}")
    print(f"Processing: {label}")
    print(f"File: {audio_path}")
    print('='*60)
    
    try:
        # Load audio file
        y, sr = librosa.load(audio_path, duration=30)
        print(f"Audio loaded: duration={len(y)/sr:.2f}s, sample_rate={sr}Hz")
        
        # Extract MFCC features
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        print(f"  MFCC shape: {mfcc.shape}")
        
        # Extract spectral centroid
        spectral = librosa.feature.spectral_centroid(y=y, sr=sr)
        print(f"  Spectral centroid shape: {spectral.shape}")
        
        # Combine features
        features = np.concatenate([mfcc.flatten(), spectral.flatten()])
        print(f"  Combined features shape: {features.shape}")
        
        # Create statistical fingerprint
        fingerprint_data = np.array([
            np.mean(features),
            np.std(features),
            np.min(features),
            np.max(features),
            np.median(features)
        ])
        
        print(f"\nRaw fingerprint statistics:")
        print(f"  Mean:   {fingerprint_data[0]:.10f}")
        print(f"  Std:    {fingerprint_data[1]:.10f}")
        print(f"  Min:    {fingerprint_data[2]:.10f}")
        print(f"  Max:    {fingerprint_data[3]:.10f}")
        print(f"  Median: {fingerprint_data[4]:.10f}")
        
        # Hash to get final fingerprint
        fingerprint = hashlib.md5(fingerprint_data.tobytes()).hexdigest()
        print(f"\nMD5 Fingerprint: {fingerprint}")
        
        return fingerprint, fingerprint_data
        
    except Exception as e:
        print(f"Error: {e}")
        return None, None

def compare_fingerprints(fp1_data, fp2_data, label1, label2):
    """Compare the raw fingerprint statistics"""
    print(f"\n{'='*60}")
    print("Comparison of Raw Statistics")
    print('='*60)
    
    if fp1_data is None or fp2_data is None:
        print("Cannot compare - one or both fingerprints failed")
        return
    
    stats = ['Mean', 'Std', 'Min', 'Max', 'Median']
    differences = []
    
    for i, stat in enumerate(stats):
        val1 = fp1_data[i]
        val2 = fp2_data[i]
        diff = abs(val1 - val2)
        pct_diff = (diff / abs(val1)) * 100 if val1 != 0 else float('inf')
        
        print(f"\n{stat}:")
        print(f"  {label1}: {val1:.10f}")
        print(f"  {label2}: {val2:.10f}")
        print(f"  Difference: {diff:.10f} ({pct_diff:.2f}%)")
        
        differences.append(diff)
    
    print(f"\n{'='*60}")
    print(f"Average absolute difference: {np.mean(differences):.10f}")
    print(f"Max difference: {max(differences):.10f}")
    
    # Check if they're close enough to be considered the same song
    if max(differences) < 0.01:
        print("\n[MATCH] Fingerprints are VERY similar (likely the same song)")
    elif max(differences) < 0.1:
        print("\n[MAYBE] Fingerprints are somewhat similar (could be the same song)")
    else:
        print("\n[DIFFERENT] Fingerprints are very different (different songs or audio processing)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python debug_fingerprint.py <audio_file_1> <audio_file_2>")
        sys.exit(1)
    
    file1 = sys.argv[1]
    file2 = sys.argv[2]
    
    # Generate fingerprints
    fp1, fp1_data = generate_fingerprint(file1, "File 1")
    fp2, fp2_data = generate_fingerprint(file2, "File 2")
    
    # Compare
    print(f"\n{'='*60}")
    print("COMPARISON SUMMARY")
    print('='*60)
    print(f"\nFile 1: {file1}")
    print(f"Fingerprint: {fp1}")
    print(f"\nFile 2: {file2}")
    print(f"Fingerprint: {fp2}")
    
    if fp1 == fp2:
        print(f"\n[EXACT MATCH] MD5 hashes are identical")
    else:
        print(f"\n[NO MATCH] MD5 hashes differ")
    
    # Compare raw statistics
    compare_fingerprints(fp1_data, fp2_data, "File 1", "File 2")
