from PIL import Image, ImageEnhance
import numpy as np
from typing import Tuple
import io

class ColorCorrectionService:
    
    @staticmethod
    def apply_protanopia_correction(image: Image.Image, strength: float = 1.0) -> Image.Image:
        """Apply correction for protanopia (red-blind)"""
        img_array = np.array(image).astype(float)
        
        correction_matrix = np.array([
            [0.567, 0.433, 0],
            [0.558, 0.442, 0],
            [0, 0.242, 0.758]
        ])
        
        corrected = np.zeros_like(img_array)
        for i in range(3):
            corrected[:, :, i] = (
                img_array[:, :, 0] * correction_matrix[i, 0] +
                img_array[:, :, 1] * correction_matrix[i, 1] +
                img_array[:, :, 2] * correction_matrix[i, 2]
            )
        
        result = (strength * corrected + (1 - strength) * img_array).clip(0, 255).astype(np.uint8)
        result_img = Image.fromarray(result)
        
        enhancer = ImageEnhance.Color(result_img)
        result_img = enhancer.enhance(1.3)
        enhancer = ImageEnhance.Contrast(result_img)
        result_img = enhancer.enhance(1.2)
        
        return result_img
    
    @staticmethod
    def apply_deuteranopia_correction(image: Image.Image, strength: float = 1.0) -> Image.Image:
        """Apply correction for deuteranopia (green-blind)"""
        img_array = np.array(image).astype(float)
        
        correction_matrix = np.array([
            [0.625, 0.375, 0],
            [0.7, 0.3, 0],
            [0, 0.3, 0.7]
        ])
        
        corrected = np.zeros_like(img_array)
        for i in range(3):
            corrected[:, :, i] = (
                img_array[:, :, 0] * correction_matrix[i, 0] +
                img_array[:, :, 1] * correction_matrix[i, 1] +
                img_array[:, :, 2] * correction_matrix[i, 2]
            )
        
        result = (strength * corrected + (1 - strength) * img_array).clip(0, 255).astype(np.uint8)
        result_img = Image.fromarray(result)
        
        enhancer = ImageEnhance.Color(result_img)
        result_img = enhancer.enhance(1.3)
        
        return result_img
    
    @staticmethod
    def apply_tritanopia_correction(image: Image.Image, strength: float = 1.0) -> Image.Image:
        """Apply correction for tritanopia (blue-yellow blind)"""
        img_array = np.array(image).astype(float)
        
        correction_matrix = np.array([
            [0.95, 0.05, 0],
            [0, 0.433, 0.567],
            [0, 0.475, 0.525]
        ])
        
        corrected = np.zeros_like(img_array)
        for i in range(3):
            corrected[:, :, i] = (
                img_array[:, :, 0] * correction_matrix[i, 0] +
                img_array[:, :, 1] * correction_matrix[i, 1] +
                img_array[:, :, 2] * correction_matrix[i, 2]
            )
        
        result = (strength * corrected + (1 - strength) * img_array).clip(0, 255).astype(np.uint8)
        result_img = Image.fromarray(result)
        
        enhancer = ImageEnhance.Contrast(result_img)
        result_img = enhancer.enhance(1.15)
        
        return result_img
    
    @staticmethod
    def correct_image(image: Image.Image, cb_type: str, strength: float = 1.0) -> Image.Image:
        """Main correction method"""
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        if cb_type == "protanopia":
            return ColorCorrectionService.apply_protanopia_correction(image, strength)
        elif cb_type == "deuteranopia":
            return ColorCorrectionService.apply_deuteranopia_correction(image, strength)
        elif cb_type == "tritanopia":
            return ColorCorrectionService.apply_tritanopia_correction(image, strength)
        else:
            raise ValueError(f"Invalid color blindness type: {cb_type}")
    
    @staticmethod
    def image_to_bytes(image: Image.Image, format: str = 'PNG') -> bytes:
        """Convert PIL Image to bytes"""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format=format)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()

