import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from backend.super_resolution import get_realesrgan_model
model, loaded = get_realesrgan_model()
print('weights_loaded:', loaded, 'model is', type(model))
