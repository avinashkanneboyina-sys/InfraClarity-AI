"""
InfraClarity AI - Preprocessing & Dataset Pipeline (src/preprocessing.py)

Contains PyTorch Dataset abstractions, patch extractors, and geometric augmentations
for paired infrastructure image restoration.
"""

import os
import json
import torch
from torch.utils.data import Dataset
import numpy as np
from PIL import Image
import torchvision.transforms.functional as TF
from typing import Tuple, List, Optional, Dict


class InfrastructurePairedDataset(Dataset):
    """
    PyTorch Dataset for paired infrastructure restoration training:
    - Input: Degraded image (blurry, foggy, dark, noisy, or low-res)
    - Target: Clean Ground-Truth image
    """
    def __init__(
        self,
        dataset_root: str,
        split: str = "train",
        patch_size: Optional[int] = 256,
        augment: bool = True
    ):
        super().__init__()
        self.dataset_root = dataset_root
        self.split = split
        self.patch_size = patch_size
        self.augment = augment and (split == "train")

        self.orig_dir = os.path.join(dataset_root, split, "original")
        self.degraded_dir = os.path.join(dataset_root, split, "degraded")

        self.samples: List[Tuple[str, str]] = []
        if os.path.exists(self.orig_dir) and os.path.exists(self.degraded_dir):
            degraded_files = sorted(os.listdir(self.degraded_dir))
            for deg_name in degraded_files:
                if not deg_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    continue
                # Match clean ground truth by base prefix
                # Example: tower_001_fog.png -> tower_001_clean.png
                parts = deg_name.split("_")
                if len(parts) >= 2:
                    base_id = "_".join(parts[:2])
                    orig_candidates = [
                        f for f in os.listdir(self.orig_dir)
                        if f.startswith(base_id)
                    ]
                    if orig_candidates:
                        self.samples.append((
                            os.path.join(self.degraded_dir, deg_name),
                            os.path.join(self.orig_dir, orig_candidates[0])
                        ))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        deg_path, orig_path = self.samples[idx]

        deg_img = Image.open(deg_path).convert("RGB")
        orig_img = Image.open(orig_path).convert("RGB")

        # Extract random or center crop if patch_size is specified
        if self.patch_size is not None:
            w, h = deg_img.size
            if w >= self.patch_size and h >= self.patch_size:
                if self.augment:
                    i = np.random.randint(0, h - self.patch_size + 1)
                    j = np.random.randint(0, w - self.patch_size + 1)
                else:
                    i = (h - self.patch_size) // 2
                    j = (w - self.patch_size) // 2
                
                deg_img = TF.crop(deg_img, i, j, self.patch_size, self.patch_size)
                orig_img = TF.crop(orig_img, i, j, self.patch_size, self.patch_size)

        # Geometric data augmentations (flip & 90-degree rotations)
        if self.augment:
            if np.random.rand() > 0.5:
                deg_img = TF.hflip(deg_img)
                orig_img = TF.hflip(orig_img)
            if np.random.rand() > 0.5:
                deg_img = TF.vflip(deg_img)
                orig_img = TF.vflip(orig_img)

        # Convert to float32 Tensor in [0.0, 1.0]
        deg_tensor = TF.to_tensor(deg_img)
        orig_tensor = TF.to_tensor(orig_img)

        return {
            "degraded": deg_tensor,
            "target": orig_tensor,
            "filename": os.path.basename(deg_path)
        }
