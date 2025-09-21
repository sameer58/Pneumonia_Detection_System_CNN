# data/prepare_data.py
import os
import shutil
import random
from sklearn.model_selection import train_test_split

def create_balanced_validation_set(original_path, target_path, val_ratio=0.2, seed=42):
    """
    Create a balanced validation set from the training data
    """
    random.seed(seed)
    
    # Create directories
    for split in ['train', 'val', 'test']:
        for category in ['NORMAL', 'PNEUMONIA']:
            os.makedirs(os.path.join(target_path, split, category), exist_ok=True)
    
    # Process each category
    for category in ['NORMAL', 'PNEUMONIA']:
        # Get all training images for this category
        train_path = os.path.join(original_path, 'train', category)
        images = [os.path.join(train_path, img) for img in os.listdir(train_path) 
                 if img.lower().endswith(('.jpeg', '.jpg', '.png'))]
        
        # Split into train and validation
        train_imgs, val_imgs = train_test_split(images, test_size=val_ratio, random_state=seed)
        
        # Copy training images
        for img_path in train_imgs:
            shutil.copy(img_path, os.path.join(target_path, 'train', category, os.path.basename(img_path)))
        
        # Copy validation images
        for img_path in val_imgs:
            shutil.copy(img_path, os.path.join(target_path, 'val', category, os.path.basename(img_path)))
        
        # Copy test images (use the original test set)
        test_path = os.path.join(original_path, 'test', category)
        if os.path.exists(test_path):
            for img_name in os.listdir(test_path):
                if img_name.lower().endswith(('.jpeg', '.jpg', '.png')):
                    shutil.copy(os.path.join(test_path, img_name), 
                               os.path.join(target_path, 'test', category, img_name))

def check_dataset_balance(path):
    """
    Check the balance of the dataset
    """
    print("Dataset balance:")
    for split in ['train', 'val', 'test']:
        print(f"\n{split.upper()}:")
        split_path = os.path.join(path, split)
        for category in ['NORMAL', 'PNEUMONIA']:
            category_path = os.path.join(split_path, category)
            if os.path.exists(category_path):
                num_images = len([f for f in os.listdir(category_path) 
                                if f.lower().endswith(('.jpeg', '.jpg', '.png'))])
                print(f"  {category}: {num_images} images")

if __name__ == "__main__":
    original_path = "data/chest_xray"
    target_path = "data"
    
    print("Creating balanced dataset...")
    create_balanced_validation_set(original_path, target_path)
    check_dataset_balance(target_path)