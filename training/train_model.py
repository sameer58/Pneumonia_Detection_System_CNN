# training/train_model.py
import tensorflow as tf
from keras import layers, models, callbacks
from keras.preprocessing.image import ImageDataGenerator
from keras.applications import DenseNet121
from keras.optimizers import Adam
import numpy as np
import matplotlib.pyplot as plt
import os
import json
from sklearn.model_selection import train_test_split
from sklearn.utils import class_weight

class PneumoniaModel:
    def __init__(self, input_shape=(224, 224, 3)):
        self.input_shape = input_shape
        self.model = None
        
    def build_densenet_model(self):
        base_model = DenseNet121(
            weights='imagenet', 
            include_top=False, 
            input_shape=self.input_shape
        )
        
        # Freeze the base model initially
        base_model.trainable = False
        
        # Add custom layers on top
        x = base_model.output
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dropout(0.5)(x)
        x = layers.Dense(256, activation='relu')(x)
        x = layers.Dropout(0.3)(x)
        predictions = layers.Dense(1, activation='sigmoid')(x)
        
        self.model = models.Model(inputs=base_model.input, outputs=predictions)
        
        return self.model
    
    def build_custom_cnn(self):
        model = models.Sequential([
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=self.input_shape),
            layers.MaxPooling2D((2, 2)),
            
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            
            layers.Conv2D(128, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            
            layers.Conv2D(256, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            
            layers.Flatten(),
            layers.Dropout(0.5),
            layers.Dense(512, activation='relu'),
            layers.Dense(1, activation='sigmoid')
        ])
        
        self.model = model
        return self.model
    
    def compile_model(self, learning_rate=0.0001):
        self.model.compile(
            optimizer=Adam(learning_rate=learning_rate),
            loss='binary_crossentropy',
            metrics=['accuracy', tf.keras.metrics.Precision(), tf.keras.metrics.Recall(), 
                    tf.keras.metrics.AUC(name='auc')]
        )
    
    def train(self, train_generator, validation_generator, class_weights=None, epochs=20):
        # Callbacks
        checkpoint = callbacks.ModelCheckpoint(
             'C:/Users/MD sameer raza/Desktop/pneumonia det/models/pneumonia_model.h5',
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        )
        
        early_stop = callbacks.EarlyStopping(
            monitor='val_loss',
            patience=5,
            restore_best_weights=True,
            verbose=1
        )
        
        reduce_lr = callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.2,
            patience=3,
            min_lr=1e-7,
            verbose=1
        )
        
        # Train the model
        history = self.model.fit(
            train_generator,
            epochs=epochs,
            validation_data=validation_generator,
            callbacks=[checkpoint, early_stop, reduce_lr],
            class_weight=class_weights
        )
        
        return history
    
    def save_model(self, path):
        self.model.save(path)
    
    def load_model(self, path):
        self.model = tf.keras.models.load_model(path)
        return self.model

def create_data_generators(train_dir, val_dir, test_dir, batch_size=32, target_size=(224, 224), validation_split=0.2):
    """
    Create data generators for training, validation, and testing
    Handles the small validation set by creating a split from training data
    """
    # Data augmentation for training
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        shear_range=0.2,
        fill_mode='nearest',
        validation_split=validation_split  # Use this to split training data
    )
    
    # Only rescaling for validation and test
    test_val_datagen = ImageDataGenerator(rescale=1./255)
    
    # Training generator - using subset of training data
    train_generator = train_datagen.flow_from_directory(
        train_dir,
        target_size=target_size,
        batch_size=batch_size,
        class_mode='binary',
        color_mode='rgb',
        subset='training',
        shuffle=True
    )
    
    # Validation generator - using another subset of training data
    validation_generator = train_datagen.flow_from_directory(
        train_dir,
        target_size=target_size,
        batch_size=batch_size,
        class_mode='binary',
        color_mode='rgb',
        subset='validation',
        shuffle=True
    )
    
    # Test generator - using the original test data
    test_generator = test_val_datagen.flow_from_directory(
        test_dir,
        target_size=target_size,
        batch_size=batch_size,
        class_mode='binary',
        color_mode='rgb',
        shuffle=False
    )
    
    return train_generator, validation_generator, test_generator

def calculate_class_weights(generator):
    """
    Calculate class weights to handle imbalanced dataset
    """
    class_weights = class_weight.compute_class_weight(
        'balanced',
        classes=np.unique(generator.classes),
        y=generator.classes
    )
    return dict(enumerate(class_weights))

if __name__ == "__main__":
    # Paths to your data directories
    train_dir = "C:/Users/MD sameer raza/Desktop/pneumonia det/data/chest_xray/training"
    test_dir = "C:/Users/MD sameer raza/Desktop/pneumonia det/data/chest_xray/val"
    val_dir = "C:/Users/MD sameer raza/Desktop/pneumonia det/data/chest_xray/test"  # This is very small, so we'll create our own validation split
    
    print("Loading and preparing data...")
    
    # Create data generators with validation split from training data
    train_gen, val_gen, test_gen = create_data_generators(
        train_dir, val_dir, test_dir, 
        batch_size=32, 
        validation_split=0.2  # 20% of training data for validation
    )
    
    # Calculate class weights to handle imbalance
    class_weights = calculate_class_weights(train_gen)
    print(f"Class weights: {class_weights}")
    
    # Build and compile model
    print("Building model...")
    model_builder = PneumoniaModel()
    model = model_builder.build_densenet_model()  # Using DenseNet for better performance
    model_builder.compile_model(learning_rate=0.0001)
    
    # Display model architecture
    model_builder.model.summary()
    
    # Train model
    print("Training model...")
    history = model_builder.train(train_gen, val_gen, class_weights=class_weights, epochs=6)
    
    # Save training history
    with open('C:/Users/MD sameer raza/Desktop/pneumonia det/models/training_history.json', 'w') as f:
        # Convert numpy values to Python native types for JSON serialization
        history_dict = {k: [float(val) for val in v] for k, v in history.history.items()}
        json.dump(history_dict, f)
    
    # Evaluate on test set
    print("Evaluating on test set...")
    test_results = model_builder.model.evaluate(test_gen)
    
    # Map results to metric names
    metric_names = model_builder.model.metrics_names
    for name, value in zip(metric_names, test_results):
        print(f"Test {name}: {value:.4f}")
    
    # Save the final model
    model_builder.save_model('C:/Users/MD sameer raza/Desktop/pneumonia det/models/pneumonia_model_final.h5')
    print("Model training complete and saved!")