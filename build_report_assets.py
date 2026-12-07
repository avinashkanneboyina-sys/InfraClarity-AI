"""
Script to prepare all visual assets, crop UI screenshots, generate VS Code explorer tree,
and generate high-resolution VS Code-style syntax-highlighted code pictures.
"""

import os
import io
from PIL import Image, ImageDraw, ImageFont
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import ImageFormatter

ASSETS_DIR = "report_assets"
CODE_DIR = "report_code_images"
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(CODE_DIR, exist_ok=True)


def crop_subimage(page_img_path, box, out_path):
    """Crops a region (left, top, right, bottom) from a rendered page image."""
    if not os.path.exists(page_img_path):
        print(f"Warning: {page_img_path} not found.")
        return
    img = Image.open(page_img_path)
    cropped = img.crop(box)
    cropped.save(out_path)
    print(f"Cropped {out_path}: {cropped.size}")


def make_vscode_code_image(code_text, filepath_title, out_path, max_lines=40):
    """Renders syntax-highlighted code snippet with VS Code dark window theme."""
    lines = code_text.strip().split("\n")[:max_lines]
    snippet = "\n".join(lines)

    formatter = ImageFormatter(
        font_name="Consolas",
        font_size=18,
        line_numbers=True,
        line_number_bg="#1e1e1e",
        line_number_fg="#858585",
        line_number_chars=3,
        style="monokai"
    )
    code_img_bytes = highlight(snippet, PythonLexer(), formatter)
    code_img = Image.open(io.BytesIO(code_img_bytes))

    title_height = 38
    total_w = max(code_img.width, 850)
    total_h = code_img.height + title_height

    final_img = Image.new("RGB", (total_w, total_h), color="#1e1e1e")
    draw = ImageDraw.Draw(final_img)

    # Top tab header background
    draw.rectangle([(0, 0), (total_w, title_height)], fill="#252526")
    draw.line([(0, title_height), (total_w, title_height)], fill="#333333", width=1)

    # Mac/VS Code window buttons
    draw.ellipse([(14, 13), (25, 24)], fill="#ff5f56")
    draw.ellipse([(33, 13), (44, 24)], fill="#ffbd2e")
    draw.ellipse([(52, 13), (63, 24)], fill="#27c93f")

    # Filepath Breadcrumb
    try:
        font = ImageFont.truetype("segoeui.ttf", 15)
    except Exception:
        font = ImageFont.load_default()
    draw.text((75, 10), filepath_title, fill="#cccccc", font=font)

    # Paste syntax-highlighted code
    final_img.paste(code_img, (0, title_height))
    final_img.save(out_path)
    print(f"Generated Code Image: {out_path} ({total_w}x{total_h})")


def generate_folder_tree_image(out_path):
    """Generates a clean VS Code-style explorer file tree graphic."""
    w, h = 800, 720
    img = Image.new("RGB", (w, h), color="#181818")
    draw = ImageDraw.Draw(img)

    # Header bar
    draw.rectangle([(0, 0), (w, 38)], fill="#252526")
    draw.text((20, 10), "EXPLORER: INFRACLARITY-AI", fill="#cccccc")

    tree_items = [
        ("📁 backend/", "#4ec9b0", 1),
        ("📄 main.py  (FastAPI REST Endpoints & SSE Streaming)", "#dcdcaa", 2),
        ("📄 image_processor.py  (Pipeline Orchestrator & Job Coordinator)", "#dcdcaa", 2),
        ("📄 enhancement.py  (Dehaze DCP, Zero-DCE, NLM, Richardson-Lucy)", "#dcdcaa", 2),
        ("📄 super_resolution.py  (Real-ESRGAN RRDBNet & Subpixel Spline)", "#dcdcaa", 2),
        ("📄 diffusion_restoration.py  (Generative Diffusion & Hallucination Guard)", "#dcdcaa", 2),
        ("📄 image_analysis.py  (Degradation Profiler & Saliency Detection)", "#dcdcaa", 2),
        ("📄 metrics.py  (PSNR, SSIM, Laplacian, Entropy, Noise Sigma)", "#dcdcaa", 2),
        ("📄 test_backend.py  (Automated 9-Stage Integration Suite)", "#9cdcfe", 2),
        ("📄 test_robustness.py  (7-Stage Edge-Case & Numerical Guard Suite)", "#9cdcfe", 2),
        ("📁 dataset/", "#4ec9b0", 1),
        ("📄 dataset_index.json  (Paired Ground-Truth Manifest)", "#ce9178", 2),
        ("📁 train/  (70% Zero-Leakage Ground-Truth & Degraded Pairs)", "#4ec9b0", 2),
        ("📁 test/  (15% Unseen Evaluation Partition)", "#4ec9b0", 2),
        ("📁 frontend/  (React 18 + Vite Inspection Console & 2.5x Loupe)", "#4ec9b0", 1),
        ("📁 models/", "#4ec9b0", 1),
        ("📦 best_restoration_model.pth  (PyTorch Deep Checkpoint)", "#ff9e3b", 2),
        ("📁 src/", "#4ec9b0", 1),
        ("📄 degradation.py  (Physics-Based Koschmieder Scattering & Motion Blur)", "#dcdcaa", 2),
        ("📄 preprocessing.py  (Paired PyTorch Dataset & Augmentations)", "#dcdcaa", 2),
        ("📄 training.py  (Composite L1 & Sobel Edge Loss Training Loop)", "#dcdcaa", 2),
        ("📄 evaluation.py  (Benchmark Evaluation & Ablation Analysis)", "#dcdcaa", 2),
        ("📁 results/  (benchmark_report.md & benchmark_report.json)", "#4ec9b0", 1),
        ("📄 streamlit_app.py  (Single-Command Interactive Demo & Split Slider)", "#569cd6", 1),
        ("📄 requirements.txt  (CPU & NVIDIA GPU Dependency Specifications)", "#569cd6", 1),
        ("📄 README.md  (Project Documentation & System Manual)", "#569cd6", 1),
    ]

    try:
        font = ImageFont.truetype("consola.ttf", 16)
    except Exception:
        font = ImageFont.load_default()

    y = 52
    for name, color, level in tree_items:
        indent = 25 * level
        draw.text((indent, y), name, fill=color, font=font)
        y += 24

    img.save(out_path)
    print(f"Generated Folder Structure Graphic: {out_path}")


def main():
    print("=== Processing Visual Figures from Document 2 ===")
    # doc2_page_2.png -> Architecture
    crop_subimage("report_assets/doc2_page_2.png", (150, 180, 1125, 1120), "report_assets/fig_architecture.png")
    # doc2_page_11.png -> Log terminal
    crop_subimage("report_assets/doc2_page_11.png", (135, 950, 1140, 1180), "report_assets/fig_sample_log.png")
    # doc2_page_12.png -> Side-by-side
    crop_subimage("report_assets/doc2_page_12.png", (180, 175, 1095, 665), "report_assets/fig_side_by_side.png")
    # doc2_page_13.png -> Telemetry Matrix
    crop_subimage("report_assets/doc2_page_13.png", (155, 230, 1120, 750), "report_assets/fig_telemetry_matrix.png")
    # doc2_page_14.png -> Pipeline Stages
    crop_subimage("report_assets/doc2_page_14.png", (185, 180, 1090, 700), "report_assets/fig_pipeline_stages.png")
    # doc2_page_15.png -> Macro Patterns
    crop_subimage("report_assets/doc2_page_15.png", (170, 170, 1105, 765), "report_assets/fig_macro_patterns.png")
    # doc2_page_16.png -> Copilot
    crop_subimage("report_assets/doc2_page_16.png", (155, 175, 1120, 640), "report_assets/fig_copilot_panel.png")

    print("\n=== Generating Project Folder Tree Graphic ===")
    generate_folder_tree_image("report_assets/fig_project_folder_structure.png")

    print("\n=== Generating High-Resolution Code Pictures ===")

    # Code Listing 1: Dark Channel Prior Dehazing
    code_listing_1 = '''def dehaze_image(img_bgr: np.ndarray, omega: float = 0.95, t0: float = 0.12, patch_size: int = 15):
    """
    Removes atmospheric fog using Dark Channel Prior (DCP) and physical
    inversion of the Koschmieder Atmospheric Scattering Model:
        J(x) = (I(x) - A) / max(t(x), t0) + A
    """
    img_f = img_bgr.astype(np.float64) / 255.0
    h, w = img_bgr.shape[:2]

    # 1. Dark Channel calculation: min across color channels + morphological erosion
    min_channel = np.min(img_f, axis=2)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (patch_size, patch_size))
    dark_channel = cv2.erode(min_channel, kernel)

    # 2. Estimate Global Atmospheric Light A (brightest 0.1% pixels in dark channel)
    num_pixels = max(1, int(h * w * 0.001))
    dark_flat = dark_channel.flatten()
    indices = np.argpartition(dark_flat, -num_pixels)[-num_pixels:]
    brightest_candidates = img_f.reshape(-1, 3)[indices]
    lum = 0.299 * brightest_candidates[:, 2] + 0.587 * brightest_candidates[:, 1] + 0.114 * brightest_candidates[:, 0]
    A = np.clip(brightest_candidates[np.argmax(lum)], 0.5, 1.0)

    # 3. Transmission map estimation & edge-preserving Guided Filter refinement
    norm_img = img_f / (A + 1e-6)
    raw_transmission = 1.0 - omega * cv2.erode(np.min(norm_img, axis=2), kernel)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float64) / 255.0
    refined_transmission = np.clip(guided_filter_np(gray, raw_transmission, r=30, eps=1e-3), t0, 1.0)

    # 4. Radiance Recovery
    recovered = (img_f - A) / refined_transmission[:, :, np.newaxis] + A
    return np.clip(recovered * 255.0, 0.0, 255.0).astype(np.uint8)'''
    make_vscode_code_image(code_listing_1, "backend > enhancement.py > dehaze_image()", "report_code_images/code_listing_1_dehazing.png")

    # Code Listing 2: Zero-DCE & Richardson-Lucy
    code_listing_2 = '''def zero_dce_curve_mapping(img_float: np.ndarray, iterations: int = 6) -> np.ndarray:
    """
    Zero-Reference Deep Curve Estimation (Zero-DCE) non-linear progressive mapping:
        LE_n(x) = LE_{n-1}(x) + A(x) * LE_{n-1}(x) * (1 - LE_{n-1}(x))
    Dynamic range expansion boosts shaded structures without overexposing skies.
    """
    x = img_float.copy()
    gray = cv2.cvtColor((img_float * 255.0).astype(np.uint8), cv2.COLOR_BGR2GRAY) / 255.0
    alpha = np.repeat(np.clip(1.0 - gray, 0.1, 0.9)[:, :, np.newaxis], 3, axis=2)
    alpha = cv2.GaussianBlur(alpha, (15, 15), 0)

    for _ in range(iterations):
        x = x + alpha * x * (1.0 - x)
        x = np.clip(x, 0.0, 1.0)
    return x

def richardson_lucy_deblur(img_gray: np.ndarray, psf: np.ndarray, iterations: int = 15) -> np.ndarray:
    """Iterative Richardson-Lucy deconvolution for optical and motion blur."""
    eps = 1e-12
    im_deconv = np.full(img_gray.shape, 0.5, dtype=np.float64)
    img_float = img_gray.astype(np.float64) / 255.0
    psf_mirror = np.flip(psf)

    for _ in range(iterations):
        conv = cv2.filter2D(im_deconv, -1, psf)
        relative_blur = img_float / (conv + eps)
        error = cv2.filter2D(relative_blur, -1, psf_mirror)
        im_deconv = np.clip(im_deconv * error, 0.0, 1.0)
    return (im_deconv * 255.0).astype(np.uint8)'''
    make_vscode_code_image(code_listing_2, "backend > enhancement.py > zero_dce_curve_mapping() & deblur", "report_code_images/code_listing_2_zerodce_deblur.png")

    # Code Listing 3: Real-ESRGAN RRDBNet
    code_listing_3 = '''class ResidualDenseBlock_5C(nn.Module):
    """Dense block with 5 convolutional layers and dense feature concatenation."""
    def __init__(self, nf=64, gc=32, bias=True):
        super().__init__()
        self.conv1 = nn.Conv2d(nf, gc, 3, 1, 1, bias=bias)
        self.conv2 = nn.Conv2d(nf + gc, gc, 3, 1, 1, bias=bias)
        self.conv3 = nn.Conv2d(nf + 2 * gc, gc, 3, 1, 1, bias=bias)
        self.conv4 = nn.Conv2d(nf + 3 * gc, gc, 3, 1, 1, bias=bias)
        self.conv5 = nn.Conv2d(nf + 4 * gc, nf, 3, 1, 1, bias=bias)
        self.lrelu = nn.LeakyReLU(negative_slope=0.2, inplace=True)

    def forward(self, x):
        x1 = self.lrelu(self.conv1(x))
        x2 = self.lrelu(self.conv2(torch.cat((x, x1), 1)))
        x3 = self.lrelu(self.conv3(torch.cat((x, x1, x2), 1)))
        x4 = self.lrelu(self.conv4(torch.cat((x, x1, x2, x3), 1)))
        x5 = self.conv5(torch.cat((x, x1, x2, x3, x4), 1))
        return x5 * 0.2 + x  # Residual scaling factor

class RRDB(nn.Module):
    """Residual-in-Residual Dense Block: 3 RDB blocks nested in a residual trunk."""
    def __init__(self, nf, gc=32):
        super().__init__()
        self.rdb1 = ResidualDenseBlock_5C(nf, gc)
        self.rdb2 = ResidualDenseBlock_5C(nf, gc)
        self.rdb3 = ResidualDenseBlock_5C(nf, gc)

    def forward(self, x):
        return (self.rdb3(self.rdb2(self.rdb1(x)))) * 0.2 + x'''
    make_vscode_code_image(code_listing_3, "backend > super_resolution.py > RRDBNet Architecture", "report_code_images/code_listing_3_realesrgan.png")

    # Code Listing 4: FastAPI REST Endpoints & Orchestration
    code_listing_4 = '''@app.post("/api/v1/jobs/enhance")
async def create_enhancement_job(
    file: UploadFile = File(...),
    preset: str = Form("auto"),
    match_original: bool = Form(False)
):
    """
    Ingests drone capture, profiles degradation metrics, and dispatches
    asynchronous job to ThreadPoolExecutor with SSE event streaming.
    """
    image_bytes = await file.read()
    job_id = str(uuid.uuid4())

    # 1. Register image and compute degradation profile
    record = image_processor.register_upload(file.filename, image_bytes)
    profile = analyze_inspection_image(record["original_path"])

    # 2. Asynchronous restoration execution
    loop = asyncio.get_running_loop()
    job_future = loop.run_in_executor(
        thread_pool,
        image_processor.execute_pipeline,
        record["image_id"],
        preset,
        profile
    )

    return JSONResponse({
        "job_id": job_id,
        "image_id": record["image_id"],
        "status": "processing",
        "sse_progress_url": f"/api/v1/jobs/{job_id}/events"
    })'''
    make_vscode_code_image(code_listing_4, "backend > main.py > create_enhancement_job()", "report_code_images/code_listing_4_main_fastapi.png")

    # Code Listing 5: Training Loop & Composite Loss
    code_listing_5 = '''class CompositeRestorationLoss(nn.Module):
    """
    Combined objective: L1 spatial reconstruction loss + Sobel edge fidelity loss.
    L_total = L1 + lambda_edge * L_gradient
    """
    def __init__(self, lambda_edge: float = 0.15, device: str = "cpu"):
        super().__init__()
        self.l1 = nn.L1Loss()
        self.grad_loss = SobelGradientLoss(device=device)
        self.lambda_edge = lambda_edge

    def forward(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        loss_l1 = self.l1(pred, target)
        loss_edge = self.grad_loss(pred, target)
        return loss_l1 + self.lambda_edge * loss_edge

def train_epoch(model, loader, criterion, optimizer, scheduler, device):
    model.train()
    total_loss = 0.0
    for batch in loader:
        x_deg = batch["degraded"].to(device)
        x_target = batch["target"].to(device)
        optimizer.zero_grad()
        pred = model(x_deg)
        loss = criterion(pred, x_target)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()
        total_loss += loss.item()
    scheduler.step()
    return total_loss / len(loader)'''
    make_vscode_code_image(code_listing_5, "src > training.py > CompositeRestorationLoss & train_epoch()", "report_code_images/code_listing_5_training.png")

    # Code Listing 6: Diffusion Restoration & Hallucination Guard
    code_listing_6 = '''def calculate_hallucination_risk(orig_bgr: np.ndarray, gen_bgr: np.ndarray) -> Dict[str, Any]:
    """
    Anti-Hallucination Guardrail: Computes structural edge divergence metric
    to ensure generative AI does not fabricate fake cracks or erase real rust.
    """
    gray_orig = cv2.cvtColor(orig_bgr, cv2.COLOR_BGR2GRAY)
    gray_gen = cv2.cvtColor(gen_bgr, cv2.COLOR_BGR2GRAY)
    if gray_orig.shape != gray_gen.shape:
        gray_orig = cv2.resize(gray_orig, (gray_gen.shape[1], gray_gen.shape[0]))

    # Canny edge maps
    edges_orig = cv2.Canny(gray_orig, 50, 150)
    edges_gen = cv2.Canny(gray_gen, 50, 150)

    # Detect newly synthesized structural contours absent in raw input
    added_edges = np.logical_and(edges_gen > 0, edges_orig == 0)
    total_gen_edges = max(1, np.sum(edges_gen > 0))
    added_edge_ratio = np.sum(added_edges) / total_gen_edges

    mean_diff = np.mean(np.abs(gray_orig.astype(np.float32) - gray_gen.astype(np.float32)))
    risk_score = round(float(min(100.0, max(5.0, (added_edge_ratio * 50.0) + (mean_diff * 1.2)))), 1)

    level = "LOW" if risk_score < 25.0 else ("MODERATE" if risk_score < 55.0 else "ELEVATED")
    return {"risk_score": risk_score, "risk_level": level, "added_edge_ratio": round(added_edge_ratio, 3)}'''
    make_vscode_code_image(code_listing_6, "backend > diffusion_restoration.py > calculate_hallucination_risk()", "report_code_images/code_listing_6_diffusion_guard.png")

    print("\nAll visual figures, project folder tree, and code images prepared successfully!")


if __name__ == "__main__":
    main()
