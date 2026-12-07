"""
InfraClarity AI - Core AI Enhancement & Restoration Pipeline (src/enhancement.py)

Unified interface providing all deep learning and computer vision restoration engines:
1. Denoising: Fast Non-Local Means & 17-layer DnCNN
2. Deblurring: Richardson-Lucy Deconvolution & Unsharp Masking
3. Dehazing: Dark Channel Prior (DCP) & Guided Filter Koschmieder Inversion
4. Low-Light: Zero-DCE (Deep Curve Estimation) & Retinex
5. Contrast: CLAHE on CIE L*a*b* Luminance
6. Super-Resolution: Real-ESRGAN (RRDBNet) & Guided Subpixel Spline
7. Zero-Hallucination Guard: Canny structural edge discrepancy & risk scoring
"""

import os
import sys

# Add backend directory to sys.path so model backbones are accessible
backend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from enhancement import (
    denoise_image,
    deblur_image,
    enhance_low_light,
    enhance_contrast,
    dehaze_image,
    DnCNN
)
from super_resolution import super_resolve_image, RRDBNet
from diffusion_restoration import restore_with_diffusion, calculate_hallucination_risk
