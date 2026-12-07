"""
InfraClarity AI - Industrial Inspection Image Restoration Web Application
Interactive Streamlit Interface for Energy & Utilities Infrastructure Inspection.

Features:
- Drag-and-drop inspection image uploader
- Built-in sample captures (Transmission Tower, Pipeline, Powerline, Substation, Solar Array)
- Optional Ground-Truth image uploader for live Full-Reference PSNR & SSIM evaluation
- 7 Industrial AI Restoration Operations (Deblur, Denoise, Dehaze, Low-Light, Contrast, Super-Res, Diffusion)
- Interactive Dual-Mode Viewport (Split Wipe Slider & Side-by-Side)
- Automated Visual-Language Degradation Diagnosis (VLM / Focus / Noise / Contrast)
- Quantitative Evaluation Telemetry Cards
- Instant High-Resolution Image Download
"""

import os
import sys
import numpy as np
import cv2

# Add backend and src directories to sys.path
root_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(root_dir, "backend")
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

try:
    import streamlit as st
    from image_processor import ImageProcessor
    from image_analysis import analyze_inspection_image
    from metrics import evaluate_image_metrics
except ImportError as e:
    print(f"Error importing modules: {e}")
    sys.exit(1)

# Set page configuration
st.set_page_config(
    page_title="InfraClarity AI - Utility Image Restoration",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("⚡ InfraClarity AI")
st.markdown("### Industrial Inspection Image Restoration for Energy & Utilities")
st.caption(
    "AI-powered restoration for drone inspection photos degraded by atmospheric fog, optical motion blur, severe underexposure, and sensor noise."
)

# Initialize ImageProcessor
upload_dir = os.path.join(backend_dir, "uploads")
output_dir = os.path.join(backend_dir, "outputs")
sample_dir = os.path.join(backend_dir, "sample_images")
processor = ImageProcessor(upload_dir=upload_dir, output_dir=output_dir)

# ==============================================================================
# Sidebar Controls
# ==============================================================================
st.sidebar.header("🛠️ Inspection Controls")

operation = st.sidebar.selectbox(
    "Enhancement Operation",
    [
        "Full Pipeline (Auto)",
        "Atmospheric Dehazing (Dark Channel Prior + Guided Filter)",
        "Deblur (Richardson-Lucy Deconvolution)",
        "Denoise (Fast Non-Local Means / DnCNN)",
        "Low-Light Enhancement (Zero-DCE Curve Mapping)",
        "Contrast Enhancement (CLAHE L*a*b*)",
        "Super-Resolution (Real-ESRGAN / Guided Subpixel)",
        "Generative Diffusion Restoration",
    ],
)

st.sidebar.markdown("---")
st.sidebar.subheader("📁 Load Sample Inspection Images")

sample_options = {
    "None (Upload My Own)": None,
    "Transmission Tower (Hazy / Blurred)": "transmission_tower_blur.jpg",
    "Pipeline Weld (Low-Light)": "pipeline_lowlight.jpg",
    "Powerline Conductor (Sensor Noise)": "powerline_noise.jpg",
    "Substation Joint (Low Contrast)": "substation_lowcontrast.jpg",
    "Solar Array (Low Resolution)": "solar_array_lowres.jpg",
}

selected_sample_label = st.sidebar.selectbox("Select Quick Sample:", list(sample_options.keys()))
selected_sample_file = sample_options[selected_sample_label]

input_bytes = None
filename = "uploaded_inspection.jpg"

if selected_sample_file:
    sample_path = os.path.join(sample_dir, selected_sample_file)
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            input_bytes = f.read()
        filename = selected_sample_file

uploaded_file = st.sidebar.file_uploader(
    "Or Drag-and-Drop Drone Photo",
    type=["jpg", "jpeg", "png", "webp", "tiff"],
)

if uploaded_file is not None:
    input_bytes = uploaded_file.read()
    filename = uploaded_file.name

# Optional Ground Truth Upload
ref_file = st.sidebar.file_uploader(
    "Optional: Ground Truth Image (for PSNR & SSIM)",
    type=["jpg", "jpeg", "png"]
)
ref_bytes = ref_file.read() if ref_file is not None else None

# Viewport display mode
st.sidebar.markdown("---")
view_mode = st.sidebar.radio(
    "Comparison Viewport Mode:",
    ["Interactive Split Slider (Wipe)", "Side-by-Side Dual Viewport"]
)

# ==============================================================================
# Main Processing Flow
# ==============================================================================
if input_bytes is not None:
    # Register upload
    record = processor.register_upload(filename, input_bytes)
    img_id = record["image_id"]
    orig_path = record["original_path"]

    img_bgr = cv2.imread(orig_path)
    if img_bgr is None:
        st.error(f"Failed to decode image from {orig_path}")
        st.stop()

    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    h_orig, w_orig = img_rgb.shape[:2]

    # 1. Automated Degradation Diagnosis
    st.subheader("🔍 Automated Image Diagnostic & Telemetry")
    analysis = analyze_inspection_image(img_bgr)

    col1, col2, col3, col4 = st.columns(4)
    blur_score = analysis["quality_metrics"]["blur_score"]
    col1.metric("Blur Score", f"{blur_score:.1f}", delta="Severe Blur" if blur_score < 100 else "Sharp", delta_color="normal" if blur_score >= 100 else "inverse")

    noise_score = analysis["quality_metrics"]["noise_estimate"]
    col2.metric("Noise Estimate", f"{noise_score:.2f}", delta="High Noise" if noise_score > 3.0 else "Clean", delta_color="normal" if noise_score <= 3.0 else "inverse")

    contrast_score = analysis["quality_metrics"]["contrast_score"]
    col3.metric("RMS Contrast", f"{contrast_score:.2f}", delta="Low Contrast" if contrast_score < 0.15 else "Normal", delta_color="normal" if contrast_score >= 0.15 else "inverse")

    component = analysis["detected_component"]["name"]
    confidence = analysis["detected_component"]["confidence"]
    col4.metric("Identified Target", component, f"{confidence*100:.0f}% Match")

    st.info(f"📋 **Diagnostic Recommendation:** {analysis['analysis_summary']}")

    # 2. Restoration Action
    st.markdown("---")
    if st.button("⚡ Run InfraClarity Restoration", type="primary"):
        with st.spinner("Executing restoration algorithms..."):
            op_map = {
                "Full Pipeline (Auto)": ("deblur", {"strength": 1.2, "method": "richardson_lucy"}),
                "Atmospheric Dehazing (Dark Channel Prior + Guided Filter)": ("dehaze", {"omega": 0.95, "t0": 0.12}),
                "Deblur (Richardson-Lucy Deconvolution)": ("deblur", {"strength": 1.2, "method": "richardson_lucy", "iterations": 12}),
                "Denoise (Fast Non-Local Means / DnCNN)": ("denoise", {"strength": 1.2, "method": "fast_nlm"}),
                "Low-Light Enhancement (Zero-DCE Curve Mapping)": ("low_light", {"boost": 1.3, "method": "zero_dce"}),
                "Contrast Enhancement (CLAHE L*a*b*)": ("contrast", {"clip_limit": 2.5, "method": "clahe_lab"}),
                "Super-Resolution (Real-ESRGAN / Guided Subpixel)": ("super_resolution", {"scale": 2, "use_neural": True}),
                "Generative Diffusion Restoration": ("diffusion", {"steps": 12, "guidance_scale": 1.5, "strength": 0.5}),
            }

            chosen_op, params = op_map[operation]
            enhanced_record = processor.enhance_image(
                img_id, chosen_op, params, reference_image_bytes=ref_bytes
            )

            enh_path = enhanced_record["enhanced_path"]
            enh_bgr = cv2.imread(enh_path)
            if enh_bgr is None:
                st.error("Failed to read restored output image.")
                st.stop()

            enh_rgb = cv2.cvtColor(enh_bgr, cv2.COLOR_BGR2RGB)
            h_enh, w_enh = enh_rgb.shape[:2]

        # 3. Interactive Comparison Viewport
        st.subheader("🖼️ Restoration Comparison Viewport")
        
        # Match dimensions for split comparison if super-resolution scaled the image
        if (h_orig, w_orig) != (h_enh, w_enh):
            img_rgb_matched = cv2.resize(img_rgb, (w_enh, h_enh), interpolation=cv2.INTER_NEAREST)
        else:
            img_rgb_matched = img_rgb

        if view_mode == "Interactive Split Slider (Wipe)":
            wipe_pos = st.slider("Scrub Comparison Slider (Left: Before | Right: After)", 0, 100, 50, step=1)
            cut_x = int((wipe_pos / 100.0) * w_enh)
            
            combined = img_rgb_matched.copy()
            combined[:, cut_x:] = enh_rgb[:, cut_x:]
            # Draw distinct vertical separator line
            cv2.line(combined, (cut_x, 0), (cut_x, h_enh), (255, 215, 0), 3)

            st.image(combined, use_container_width=True)
            col_l, col_r = st.columns(2)
            col_l.caption(f"⬅️ Left side: Degraded Original ({wipe_pos}%)")
            col_r.caption(f"➡️ Right side: Restored InfraClarity ({100-wipe_pos}%)")

        else:  # Side-by-Side Dual Viewport
            col_left, col_right = st.columns(2)
            with col_left:
                st.markdown("#### 🔴 BEFORE (Degraded Drone Capture)")
                st.image(img_rgb, use_container_width=True)
                st.caption(f"Original: {w_orig}x{h_orig} px")
            with col_right:
                st.markdown("#### 🟢 AFTER (InfraClarity Restored)")
                st.image(enh_rgb, use_container_width=True)
                st.caption(f"Restored: {w_enh}x{h_enh} px | Model: {enhanced_record['model_used']}")

        # 4. Quantitative Metrics Telemetry
        st.markdown("---")
        st.subheader("📊 Quantitative Image Quality Telemetry")
        
        metrics = enhanced_record.get("metrics", {})
        latency = enhanced_record.get("processing_time_ms", 0.0)

        nr_metrics = metrics.get("no_reference_metrics", {})
        enh_nr = nr_metrics.get("enhanced", {})
        rel_change = nr_metrics.get("relative_change", {})
        fr_metrics = metrics.get("full_reference_metrics", {})

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Latency", f"{latency:.1f} ms")
        
        lap_val = enh_nr.get("sharpness_laplacian", 0.0)
        lap_gain = rel_change.get("sharpness_gain_pct", 0.0)
        m2.metric("Laplacian Focus", f"{lap_val:.1f}", f"{lap_gain:+.1f}%")

        entropy_val = enh_nr.get("shannon_entropy_bits", 0.0)
        entropy_gain = rel_change.get("entropy_gain_pct", 0.0)
        m3.metric("Shannon Entropy", f"{entropy_val:.2f} bpp", f"{entropy_gain:+.1f}%")

        noise_val = enh_nr.get("estimated_noise_sigma", 0.0)
        noise_red = rel_change.get("noise_reduction_pct", 0.0)
        m4.metric("Noise Sigma", f"{noise_val:.2f}", f"{noise_red:+.1f}% Cleaned")

        if fr_metrics.get("reference_available"):
            psnr_val = fr_metrics.get("psnr", 0.0)
            ssim_val = fr_metrics.get("ssim", 0.0)
            m5.metric("PSNR / SSIM", f"{psnr_val:.2f} dB", f"SSIM: {ssim_val:.4f}")
        else:
            contrast_val = enh_nr.get("rms_contrast_pct", 0.0)
            contrast_change = rel_change.get("contrast_change_pct", 0.0)
            m5.metric("RMS Contrast", f"{contrast_val:.1f}%", f"{contrast_change:+.1f}%")

        # Generative AI Disclaimer if applicable
        if enhanced_record.get("is_generative_ai"):
            st.warning(
                "⚠️ **Regulatory Disclaimer (Zero-Hallucination Guard):** This enhancement used Generative AI. "
                "The image is certified for visual inspection assistance only. "
                "Non-Destructive Testing (NDT) sign-offs must cross-reference original unedited captures."
            )

        # 5. Download Button
        st.markdown("---")
        with open(enh_path, "rb") as f:
            st.download_button(
                label="📥 Download High-Resolution Restored Image",
                data=f.read(),
                file_name=f"infraclarity_restored_{filename}",
                mime="image/png",
                use_container_width=True
            )
else:
    st.info("👈 Please select a sample inspection image from the sidebar or drag-and-drop a drone capture to begin.")
