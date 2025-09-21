# data/analyze_dataset.py
import os
from collections import Counter
import matplotlib.pyplot as plt

def analyze_dataset(base_path):
    print("Analyzing dataset structure...")
    
    for split in ['train', 'test', 'val']:
        split_path = os.path.join(base_path, split)
        if os.path.exists(split_path):
            print(f"\n{split.upper()} SET:")
            for category in ['NORMAL', 'PNEUMONIA']:
                category_path = os.path.join(split_path, category)
                if os.path.exists(category_path):
                    num_images = len([f for f in os.listdir(category_path) 
                                    if f.lower().endswith(('.jpeg', '.jpg', '.png'))])
                    print(f"  {category}: {num_images} images")
                else:
                    print(f"  {category}: Directory not found")
        else:
            print(f"\n{split.upper()} SET: Directory not found")

def check_image_sizes(base_path, sample_size=5):
    print("\nChecking image sizes...")
    from PIL import Image
    
    for split in ['train', 'test', 'val']:
        split_path = os.path.join(base_path, split)
        if os.path.exists(split_path):
            print(f"\n{split.upper()} SET image sizes:")
            for category in ['NORMAL', 'PNEUMONIA']:
                category_path = os.path.join(split_path, category)
                if os.path.exists(category_path):
                    images = [f for f in os.listdir(category_path) 
                             if f.lower().endswith(('.jpeg', '.jpg', '.png'))]
                    
                    if images:
                        # Check first few images
                        sizes = []
                        for img_name in images[:sample_size]:
                            img_path = os.path.join(category_path, img_name)
                            with Image.open(img_path) as img:
                                sizes.append(img.size)
                        
                        print(f"  {category}: Sample sizes {sizes}")

if __name__ == "__main__":
    base_path = "data/chest_xray"
    analyze_dataset(base_path)
    check_image_sizes(base_path)