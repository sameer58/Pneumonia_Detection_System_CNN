# utils/visualization.py
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from keras import models
import cv2
from PIL import Image
import os


def create_heatmap(model, img_array, original_img, layer_name=None):
    """
    Create a Grad-CAM heatmap overlay on the original image.
    Returns a PIL.Image object.
    """
    try:
        # Ensure original_img is a PIL Image
        if not isinstance(original_img, Image.Image):
            original_img = Image.fromarray(np.uint8(original_img))

        # Find last convolutional layer if not provided
        if layer_name is None:
            for layer in reversed(model.layers):
                if hasattr(layer, "output_shape") and len(layer.output_shape) == 4:
                    layer_name = layer.name
                    break

        if layer_name is None:
            print("⚠️ No convolutional layer found. Returning original image.")
            return original_img

        # Build gradient model
        grad_model = models.Model(
            [model.inputs],
            [model.get_layer(layer_name).output, model.output]
        )

        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)
            loss = predictions[:, 0]

        grads = tape.gradient(loss, conv_outputs)[0]
        output = conv_outputs[0]

        # Compute channel weights
        weights = tf.reduce_mean(grads, axis=(0, 1))
        cam = np.zeros(output.shape[0:2], dtype=np.float32)

        for i, w in enumerate(weights):
            cam += w * output[:, :, i]

        # Normalize CAM
        cam = np.maximum(cam, 0)
        if np.max(cam) > 0:
            cam = cam / np.max(cam)

        # Convert tensor to numpy if needed
        if hasattr(cam, "numpy"):
            cam = cam.numpy()

        # Resize to original image size
        cam = cv2.resize(cam, (original_img.size[0], original_img.size[1]))

        # Create heatmap
        heatmap = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
        heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)

        # Convert original image to numpy
        original_img_array = np.array(original_img, dtype=np.float32)

        # Overlay heatmap
        heatmap = heatmap.astype(np.float32)
        superimposed_img = heatmap * 0.4 + original_img_array * 0.6
        superimposed_img = np.clip(superimposed_img, 0, 255).astype("uint8")

        return Image.fromarray(superimposed_img)

    except Exception as e:
        print(f"❌ Error creating heatmap: {e}")
        import traceback
        traceback.print_exc()
        return original_img


def save_heatmap(model, img_array, original_img, save_path, layer_name=None):
    """
    Generate and save a heatmap image to the specified path.
    """
    heatmap_img = create_heatmap(model, img_array, original_img, layer_name)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    heatmap_img.save(save_path)
    print(f"✅ Heatmap saved at: {save_path}")
    return heatmap_img


def plot_training_history(history):
    """
    Plot training history for accuracy and loss.
    Returns a matplotlib Figure object.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    # Accuracy
    ax1.plot(history.history.get("accuracy", []), label="Training Accuracy")
    ax1.plot(history.history.get("val_accuracy", []), label="Validation Accuracy")
    ax1.set_title("Model Accuracy")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Accuracy")
    ax1.legend()

    # Loss
    ax2.plot(history.history.get("loss", []), label="Training Loss")
    ax2.plot(history.history.get("val_loss", []), label="Validation Loss")
    ax2.set_title("Model Loss")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Loss")
    ax2.legend()

    plt.tight_layout()
    return fig
