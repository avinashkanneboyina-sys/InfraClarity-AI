"""
InfraClarity AI - Synthetic Dataset Generator & Splitter (scripts/prepare_dataset.py)

Generates paired Ground-Truth and Degraded infrastructure images, split into
Train (70%), Validation (15%), and Test (15%) partitions with zero data leakage.
"""

import os
import sys
import math
import json
import random
import numpy as np
import cv2

# Add project root to sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from src.degradation import (
    apply_motion_blur,
    apply_gaussian_blur,
    apply_atmospheric_fog,
    apply_low_light,
    apply_sensor_noise,
    apply_downsampling
)

DATASET_ROOT = os.path.join(root_dir, "dataset")


def draw_transmission_tower(seed: int = 42) -> np.ndarray:
    """Renders a sharp, clear Ground-Truth high-voltage lattice tower."""
    np.random.seed(seed)
    w, h = 800, 1000
    img = np.zeros((h, w, 3), dtype=np.uint8)

    # Crisp sky background
    for y in range(h):
        r = int(170 + 50 * (y / h))
        g = int(200 + 35 * (y / h))
        b = int(235 - 30 * (y / h))
        img[y, :] = (b, g, r)

    cx = w // 2
    top_y = 120
    base_y = 920
    top_w = 45
    base_w = 230
    tower_color = (48, 52, 58)

    # Steel legs
    cv2.line(img, (cx - top_w, top_y), (cx - base_w, base_y), tower_color, 7)
    cv2.line(img, (cx + top_w, top_y), (cx + base_w, base_y), tower_color, 7)

    # Cross bracing lattice
    steps = 12
    for i in range(steps):
        t1 = i / steps
        t2 = (i + 1) / steps
        y1 = int(top_y + (base_y - top_y) * t1)
        y2 = int(top_y + (base_y - top_y) * t2)
        w1 = int(top_w + (base_w - top_w) * t1)
        w2 = int(top_w + (base_w - top_w) * t2)
        cv2.line(img, (cx - w1, y1), (cx + w1, y1), tower_color, 4)
        cv2.line(img, (cx - w1, y1), (cx + w2, y2), tower_color, 3)
        cv2.line(img, (cx + w1, y1), (cx - w2, y2), tower_color, 3)

    # Horizontal crossarms
    for arm_y, arm_w in [(280, 340), (440, 390), (600, 320)]:
        cv2.line(img, (cx - arm_w, arm_y), (cx + arm_w, arm_y), tower_color, 8)
        # Hanging porcelain insulator strings
        for sign in [-1, 1]:
            ix = cx + sign * (arm_w - 20)
            for d in range(7):
                dy = arm_y + 12 + d * 14
                cv2.ellipse(img, (ix, dy), (12, 6), 0, 0, 360, (130, 140, 150), -1)
                cv2.ellipse(img, (ix, dy), (12, 6), 0, 0, 360, (40, 40, 40), 1)
            # Power line wire
            wire_y = arm_y + 12 + 7 * 14
            cv2.line(img, (0, wire_y - 15), (w, wire_y + 20), (35, 40, 45), 3)

    return img


def draw_pipeline_welds(seed: int = 101) -> np.ndarray:
    """Renders a sharp, clear Ground-Truth industrial oil/gas pipeline with weld seams."""
    np.random.seed(seed)
    w, h = 900, 700
    img = np.zeros((h, w, 3), dtype=np.uint8)

    # Industrial plant background wall
    for y in range(h):
        val = int(80 + 30 * (y / h))
        img[y, :] = (val, val + 5, val + 10)

    pipe_y = 350
    radius = 110

    # 3D shaded metallic cylinder
    for y in range(pipe_y - radius, pipe_y + radius):
        rel = (y - pipe_y) / radius
        intensity = max(0.15, math.cos(rel * (math.pi / 2.1)))
        b = int(120 * intensity)
        g = int(135 * intensity)
        r = int(150 * intensity)
        img[y, :] = (b, g, r)

    # Weld seam collar
    weld_x = 450
    cv2.rectangle(img, (weld_x - 12, pipe_y - radius - 15), (weld_x + 12, pipe_y + radius + 15), (90, 100, 110), -1)
    # Bolted flange ring
    for angle in range(0, 360, 30):
        rad = math.radians(angle)
        bx = int(weld_x + math.sin(rad) * 4)
        by = int(pipe_y + math.cos(rad) * (radius + 8))
        cv2.circle(img, (bx, by), 4, (180, 190, 200), -1)

    # Clear rust spots / corrosion pits on surface
    rust_centers = [(320, 360), (335, 368), (560, 340), (580, 355), (280, 330)]
    for rx, ry in rust_centers:
        cv2.circle(img, (rx, ry), 9, (25, 45, 120), -1)  # Rust orange/brown
        cv2.circle(img, (rx + 2, ry - 1), 5, (15, 30, 85), -1)

    return img


def draw_concrete_crack(seed: int = 202) -> np.ndarray:
    """Renders a sharp Ground-Truth concrete foundation with a hairline fracture defect."""
    np.random.seed(seed)
    w, h = 800, 800
    # Concrete mottled surface
    noise_tex = np.random.normal(160, 15, (h, w, 3)).astype(np.float32)
    img = np.clip(noise_tex, 110, 210).astype(np.uint8)

    # Hairline fracture / crack path
    crack_pts = []
    cur_x = 400
    for y in range(100, 700, 8):
        cur_x += int(np.random.choice([-3, -2, -1, 0, 1, 2, 3]))
        crack_pts.append((cur_x, y))

    for p in range(len(crack_pts) - 1):
        cv2.line(img, crack_pts[p], crack_pts[p+1], (35, 35, 40), 2)
        # Micro-fissure branch
        if p % 18 == 0:
            branch_end = (crack_pts[p][0] + np.random.randint(-25, 25), crack_pts[p][1] + 20)
            cv2.line(img, crack_pts[p], branch_end, (45, 45, 50), 1)

    return img


def build_synthetic_dataset(num_samples_per_category: int = 5):
    """
    Builds paired dataset and partitions into train, validation, and test splits.
    """
    categories = [
        ("tower", draw_transmission_tower),
        ("pipeline", draw_pipeline_welds),
        ("crack", draw_concrete_crack)
    ]

    all_pairs = []

    print("[Phase 2] Generating paired ground-truth and degraded inspection dataset...")

    for cat_name, generator_fn in categories:
        for idx in range(num_samples_per_category):
            seed = 1000 * (idx + 1) + len(cat_name)
            clean_gt = generator_fn(seed=seed)
            base_id = f"{cat_name}_{idx+1:03d}"

            # Create degradation variants
            degradations = {
                "blur": apply_motion_blur(clean_gt, kernel_size=19, angle_degrees=35.0),
                "defocus": apply_gaussian_blur(clean_gt, kernel_size=17, sigma=3.5),
                "fog": apply_atmospheric_fog(clean_gt, beta=0.85, airlight=0.88),
                "lowlight": apply_low_light(clean_gt, gamma=2.2, alpha=0.35),
                "noise": apply_sensor_noise(clean_gt, shot_noise_scale=0.04, read_noise_std=15.0),
                "lowres": apply_downsampling(clean_gt, scale_factor=4, keep_original_resolution=True)
            }

            for deg_type, deg_img in degradations.items():
                all_pairs.append({
                    "base_id": base_id,
                    "category": cat_name,
                    "deg_type": deg_type,
                    "clean_gt": clean_gt,
                    "degraded": deg_img
                })

    # Shuffle by base_id to prevent data leakage (all degradations of a sample stay in same split)
    unique_ids = list(set(item["base_id"] for item in all_pairs))
    random.seed(42)
    random.shuffle(unique_ids)

    n_total = len(unique_ids)
    n_train = max(1, int(0.70 * n_total))
    n_val = max(1, int(0.15 * n_total))
    
    train_ids = set(unique_ids[:n_train])
    val_ids = set(unique_ids[n_train:n_train + n_val])
    test_ids = set(unique_ids[n_train + n_val:])

    # Create directory tree
    index_records = []
    for split_name, id_set in [("train", train_ids), ("validation", val_ids), ("test", test_ids)]:
        orig_dir = os.path.join(DATASET_ROOT, split_name, "original")
        deg_dir = os.path.join(DATASET_ROOT, split_name, "degraded")
        os.makedirs(orig_dir, exist_ok=True)
        os.makedirs(deg_dir, exist_ok=True)

        split_items = [item for item in all_pairs if item["base_id"] in id_set]
        
        # Save unique clean ground-truths
        saved_cleans = set()
        for item in split_items:
            clean_filename = f"{item['base_id']}_clean.png"
            clean_path = os.path.join(orig_dir, clean_filename)
            if clean_filename not in saved_cleans:
                cv2.imwrite(clean_path, item["clean_gt"])
                saved_cleans.add(clean_filename)

            deg_filename = f"{item['base_id']}_{item['deg_type']}.png"
            deg_path = os.path.join(deg_dir, deg_filename)
            cv2.imwrite(deg_path, item["degraded"])

            index_records.append({
                "split": split_name,
                "base_id": item["base_id"],
                "category": item["category"],
                "degradation": item["deg_type"],
                "clean_path": os.path.relpath(clean_path, DATASET_ROOT),
                "degraded_path": os.path.relpath(deg_path, DATASET_ROOT)
            })

    # Write dataset manifest index
    index_path = os.path.join(DATASET_ROOT, "dataset_index.json")
    with open(index_path, "w") as f:
        json.dump(index_records, f, indent=2)

    print(f"[Phase 2] Dataset successfully generated at {DATASET_ROOT}:")
    print(f"  - Train base samples: {len(train_ids)} ({len([x for x in index_records if x['split'] == 'train'])} paired images)")
    print(f"  - Validation base samples: {len(val_ids)} ({len([x for x in index_records if x['split'] == 'validation'])} paired images)")
    print(f"  - Test base samples: {len(test_ids)} ({len([x for x in index_records if x['split'] == 'test'])} paired images)")
    print(f"  - Total paired degradation images: {len(index_records)}")


if __name__ == "__main__":
    build_synthetic_dataset(num_samples_per_category=4)
