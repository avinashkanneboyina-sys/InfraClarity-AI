"""
InfraClarity AI - Physics-Based Synthetic Degradation Engine (src/degradation.py)

Implements realistic atmospheric and optical degradation models for drone-based
infrastructure inspection imagery:
1. Motion & Defocus Blur (Gimbal shake, wind gusts, lens defocus)
2. Atmospheric Fog & Haze (Koschmieder atmospheric scattering model)
3. Low-Light & Underexposure (Shadowed pipeline trenches, overcast twilight)
4. Poisson-Gaussian Sensor Noise (Photonic shot noise + sensor read noise)
5. Low-Resolution Downsampling (Sub-Nyquist telephoto sampling)
"""

import math
import numpy as np
import cv2
from typing import Tuple, Optional


def apply_motion_blur(
    image: np.ndarray,
    kernel_size: int = 17,
    angle_degrees: float = 35.0
) -> np.ndarray:
    """
    Simulates linear motion blur caused by drone flight velocity or gimbal vibration.
    
    Formula:
        I_blur(x, y) = (I * K_motion)(x, y)
    where K_motion is a 1D normalized directional kernel rotated by angle_degrees.
    """
    if kernel_size % 2 == 0:
        kernel_size += 1

    kernel = np.zeros((kernel_size, kernel_size), dtype=np.float32)
    center = kernel_size // 2

    # Draw line along angle
    rad = math.radians(angle_degrees)
    dx = math.cos(rad) * (kernel_size / 2.0)
    dy = math.sin(rad) * (kernel_size / 2.0)

    p1 = (int(round(center - dx)), int(round(center - dy)))
    p2 = (int(round(center + dx)), int(round(center + dy)))
    cv2.line(kernel, p1, p2, 1.0, 1)

    k_sum = kernel.sum()
    if k_sum > 0:
        kernel /= k_sum

    return cv2.filter2D(image, -1, kernel)


def apply_gaussian_blur(
    image: np.ndarray,
    kernel_size: int = 15,
    sigma: float = 3.5
) -> np.ndarray:
    """
    Simulates optical defocus blur when the drone camera fails to focus on fine wires or cracks.
    """
    if kernel_size % 2 == 0:
        kernel_size += 1
    return cv2.GaussianBlur(image, (kernel_size, kernel_size), sigmaX=sigma, sigmaY=sigma)


def apply_atmospheric_fog(
    image: np.ndarray,
    beta: float = 0.85,
    airlight: float = 0.88,
    depth_gradient: bool = True
) -> np.ndarray:
    """
    Simulates atmospheric haze and fog using the physical Koschmieder Scattering Model:
        I(x) = J(x) * t(x) + A * (1 - t(x))
    
    Parameters:
        image: Clear input image J(x), normalized [0, 255] uint8.
        beta: Atmospheric extinction/scattering coefficient (higher = thicker fog).
        airlight: Global atmospheric light intensity A (typically 0.75 - 0.95 for white/gray fog).
        depth_gradient: When True, simulates depth where top of frame (sky/distance) is farther
                        away than the foreground base.
    """
    img_float = image.astype(np.float32) / 255.0
    h, w = image.shape[:2]

    if depth_gradient:
        # Create a smooth depth map d(x, y) in [0.2, 1.5]
        # Distant background at top (high d), closer foreground at bottom (lower d)
        y_coords = np.linspace(1.2, 0.4, h, dtype=np.float32)
        depth_map = np.repeat(y_coords[:, np.newaxis], w, axis=1)
    else:
        depth_map = np.ones((h, w), dtype=np.float32)

    # Transmission map t(x) = exp(-beta * d(x))
    transmission = np.exp(-beta * depth_map)
    transmission = np.clip(transmission, 0.05, 1.0)
    transmission = transmission[:, :, np.newaxis]

    # Koschmieder scattering equation
    a_val = float(airlight)
    foggy = img_float * transmission + a_val * (1.0 - transmission)
    foggy = np.clip(foggy * 255.0, 0.0, 255.0).astype(np.uint8)
    return foggy


def apply_low_light(
    image: np.ndarray,
    gamma: float = 2.2,
    alpha: float = 0.35
) -> np.ndarray:
    """
    Simulates severe underexposure and low-light inspection conditions
    (e.g., overcast twilight flight, shaded pipeline casings).
    
    Formula:
        I_dark = alpha * (I / 255.0)^gamma * 255.0
    """
    img_float = image.astype(np.float32) / 255.0
    darkened = alpha * np.power(img_float, gamma)
    darkened = np.clip(darkened * 255.0, 0.0, 255.0).astype(np.uint8)
    return darkened


def apply_sensor_noise(
    image: np.ndarray,
    shot_noise_scale: float = 0.04,
    read_noise_std: float = 14.0
) -> np.ndarray:
    """
    Simulates heteroscedastic Poisson-Gaussian sensor noise common to high-ISO drone captures:
    - Shot noise: Dependent on photon arrival rates (variance proportional to signal intensity).
    - Read noise: Thermal & electronics Gaussian noise (zero-mean, constant variance).
    """
    img_float = image.astype(np.float32)

    # Poisson shot noise approximation: variance = shot_noise_scale * intensity
    shot_variance = np.maximum(img_float * shot_noise_scale, 0.1)
    shot_noise = np.random.normal(0, np.sqrt(shot_variance))

    # Additive Gaussian read noise
    read_noise = np.random.normal(0, read_noise_std, img_float.shape)

    noisy = img_float + shot_noise + read_noise
    return np.clip(noisy, 0.0, 255.0).astype(np.uint8)


def apply_downsampling(
    image: np.ndarray,
    scale_factor: int = 4,
    keep_original_resolution: bool = True
) -> np.ndarray:
    """
    Simulates sub-Nyquist low-resolution captures when drones must inspect from a safe distance.
    
    If keep_original_resolution is True, the image is downscaled then bicubic upscaled back
    to match the original dimensions, simulating blur/pixelation while preserving spatial shape.
    If False, the image is returned at (H/scale, W/scale) for super-resolution training pairs.
    """
    h, w = image.shape[:2]
    low_w = max(1, w // scale_factor)
    low_h = max(1, h // scale_factor)

    downscaled = cv2.resize(image, (low_w, low_h), interpolation=cv2.INTER_AREA)

    if keep_original_resolution:
        return cv2.resize(downscaled, (w, h), interpolation=cv2.INTER_CUBIC)
    return downscaled


def generate_degradation_suite(image: np.ndarray) -> dict:
    """
    Applies all standard industrial degradation models to a single clean image,
    returning a dictionary of degraded variants.
    """
    return {
        "motion_blur": apply_motion_blur(image, kernel_size=19, angle_degrees=40.0),
        "defocus_blur": apply_gaussian_blur(image, kernel_size=15, sigma=3.2),
        "atmospheric_fog": apply_atmospheric_fog(image, beta=0.9, airlight=0.86),
        "low_light": apply_low_light(image, gamma=2.0, alpha=0.38),
        "sensor_noise": apply_sensor_noise(image, shot_noise_scale=0.05, read_noise_std=16.0),
        "low_resolution": apply_downsampling(image, scale_factor=4, keep_original_resolution=True)
    }
