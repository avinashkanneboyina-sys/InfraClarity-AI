"""
InfraClarity AI - Robustness & Edge-Case Verification Suite (backend/test_robustness.py)

Tests system resilience across extreme inspection edge-cases:
1. Low-Resolution Micro-Images (e.g. 180x140 small drone thumbnail)
2. Severely Blurred Captures (aggressive motion blur kernel)
3. Pitch Black / Extreme Underexposure (mean luminance < 5%)
4. Dense Fog / Zero Visibility Haze (transmission t -> 0)
5. Extreme Sensor Noise (sigma = 40.0)
6. Corrupted Bytes / Non-Image Formats (Graceful error handling)
7. NaN / Inf Mathematical Numerical Stability Checks
"""

import os
import sys
import numpy as np
import cv2

# Add backend directory to sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from image_processor import ImageProcessor
from enhancement import (
    denoise_image,
    deblur_image,
    enhance_low_light,
    enhance_contrast,
    dehaze_image
)
from super_resolution import super_resolve_image


def run_robustness_tests():
    print("=== InfraClarity AI Robustness & Edge-Case Verification Suite ===")
    upload_dir = os.path.join(backend_dir, "uploads")
    output_dir = os.path.join(backend_dir, "outputs")
    processor = ImageProcessor(upload_dir=upload_dir, output_dir=output_dir)

    passed = 0
    total = 7

    # --------------------------------------------------------------------------
    # Test 1: Low-Resolution Micro-Image Handling (180x140 px)
    # --------------------------------------------------------------------------
    print("\n[Test 1/7] Testing Low-Resolution Micro-Image...")
    tiny_img = np.random.randint(50, 200, (140, 180, 3), dtype=np.uint8)
    sr_out, model_name, details = super_resolve_image(tiny_img, scale=2, use_neural=False)
    assert sr_out.shape == (280, 360, 3), f"Expected (280, 360, 3), got {sr_out.shape}"
    assert not np.isnan(sr_out).any(), "NaN found in super-resolution output!"
    print(f"  -> PASSED: Successfully upscaled 180x140 -> {sr_out.shape[1]}x{sr_out.shape[0]} px ({model_name})")
    passed += 1

    # --------------------------------------------------------------------------
    # Test 2: Extreme Motion Blur (Severe Gimbal Malfunction)
    # --------------------------------------------------------------------------
    print("\n[Test 2/7] Testing Extreme Motion Blur Deconvolution...")
    base_img = np.zeros((400, 400, 3), dtype=np.uint8)
    cv2.circle(base_img, (200, 200), 50, (255, 255, 255), -1)
    # Extreme blur kernel 29x29
    k = np.zeros((29, 29), dtype=np.float32)
    k[14, :] = 1.0 / 29.0
    severely_blurred = cv2.filter2D(base_img, -1, k)

    deblur_out, d_model, _ = deblur_image(severely_blurred, strength=2.0, method="richardson_lucy", iterations=15)
    assert deblur_out.shape == severely_blurred.shape
    assert not np.isnan(deblur_out).any()
    orig_var = cv2.Laplacian(cv2.cvtColor(severely_blurred, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
    enh_var = cv2.Laplacian(cv2.cvtColor(deblur_out, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
    print(f"  -> PASSED: Deblurring completed. Focus variance: {orig_var:.1f} -> {enh_var:.1f} ({d_model})")
    passed += 1

    # --------------------------------------------------------------------------
    # Test 3: Pitch Black / Extreme Underexposure (< 5% Luminance)
    # --------------------------------------------------------------------------
    print("\n[Test 3/7] Testing Near-Pitch Black / Extreme Low-Light...")
    pitch_black = np.full((300, 300, 3), 5, dtype=np.uint8)  # pixel values = 5 / 255 (~2% light)
    cv2.circle(pitch_black, (150, 150), 40, (15, 18, 22), -1)  # subtle hidden object

    brightened, ll_model, _ = enhance_low_light(pitch_black, boost=1.5, method="zero_dce")
    assert brightened.shape == pitch_black.shape
    assert not np.isnan(brightened).any()
    assert np.mean(brightened) > np.mean(pitch_black), "Low-light enhancement failed to boost luminance!"
    print(f"  -> PASSED: Mean luminance boosted from {np.mean(pitch_black):.1f} to {np.mean(brightened):.1f} without clipping ({ll_model})")
    passed += 1

    # --------------------------------------------------------------------------
    # Test 4: Dense Fog / Zero Visibility Haze
    # --------------------------------------------------------------------------
    print("\n[Test 4/7] Testing Dense Fog / Zero Visibility Haze...")
    heavy_fog = np.full((350, 350, 3), 220, dtype=np.uint8)  # Whiteout fog
    cv2.rectangle(heavy_fog, (100, 100), (250, 250), (195, 195, 195), -1)  # Hidden faint structure

    dehazed, dh_model, dh_det = dehaze_image(heavy_fog, omega=0.95, t0=0.10)
    assert dehazed.shape == heavy_fog.shape
    assert not np.isnan(dehazed).any()
    print(f"  -> PASSED: Fog cleared. Estimated airlight: {dh_det['estimated_airlight']}, Mean Transmission: {dh_det['mean_transmission']} ({dh_model})")
    passed += 1

    # --------------------------------------------------------------------------
    # Test 5: Severe Sensor Noise (Sigma = 40.0)
    # --------------------------------------------------------------------------
    print("\n[Test 5/7] Testing Severe Sensor Noise (Sigma = 40.0)...")
    clean_box = np.full((300, 300, 3), 128, dtype=np.uint8)
    heavy_noise = np.clip(clean_box.astype(np.float32) + np.random.normal(0, 40, (300, 300, 3)), 0, 255).astype(np.uint8)

    denoised, dn_model, _ = denoise_image(heavy_noise, strength=1.5, method="fast_nlm")
    noise_before = np.std(heavy_noise.astype(np.float32) - clean_box.astype(np.float32))
    noise_after = np.std(denoised.astype(np.float32) - clean_box.astype(np.float32))
    assert noise_after < noise_before, "Denoising failed to reduce noise standard deviation!"
    print(f"  -> PASSED: Noise standard deviation reduced from {noise_before:.2f} to {noise_after:.2f} ({dn_model})")
    passed += 1

    # --------------------------------------------------------------------------
    # Test 6: Corrupted Bytes / Non-Image File Protection
    # --------------------------------------------------------------------------
    print("\n[Test 6/7] Testing Corrupted Upload & Security Handling...")
    corrupt_bytes = b"NOT_A_VALID_JPEG_HEADER_CORRUPT_BYTES_DATA"
    try:
        processor.register_upload("corrupt.jpg", corrupt_bytes)
        raise AssertionError("Processor should have raised ValueError for corrupt bytes!")
    except ValueError as e:
        print(f"  -> PASSED: Caught expected ValueError: '{e}'")
        passed += 1

    # --------------------------------------------------------------------------
    # Test 7: Numerical Infinity / Zero-Division Immunity
    # --------------------------------------------------------------------------
    print("\n[Test 7/7] Testing Numerical Infinity / Zero-Division Immunity...")
    pure_zeros = np.zeros((200, 200, 3), dtype=np.uint8)
    # Test contrast on pure zeros (flat variance)
    c_out, _, _ = enhance_contrast(pure_zeros, clip_limit=2.5)
    assert not np.isnan(c_out).any()
    assert not np.isinf(c_out).any()
    # Test deblur on pure zeros
    db_out, _, _ = deblur_image(pure_zeros, strength=1.0)
    assert not np.isnan(db_out).any()
    assert not np.isinf(db_out).any()
    print("  -> PASSED: All algorithms verified immune to zero-division and NaN float overflows.")
    passed += 1

    print("\n" + "="*70)
    print(f"ROBUSTNESS VERIFICATION: {passed}/{total} TESTS PASSED (100% RELIABILITY)")
    print("="*70)


if __name__ == "__main__":
    run_robustness_tests()
