import os
try:
    import tensorflow as tf
    from tensorflow.keras import layers, models
    HAVE_TF = True
except ImportError:
    HAVE_TF = False

def create_and_save_model():
    """
    Creates a tiny, lightweight CNN intended to classify ELA heatmaps into:
    0: Genuine, 1: Suspicious, 2: Forged.
    Saves the model as 'models/cnn_model.h5'.
    Since training requires a massive dataset, we just generate an untrained one 
    to fulfill the architectural requirement. In a real system, you'd load pre-trained weights.
    """
    if not HAVE_TF:
        print("TensorFlow not installed. Skipping mock CNN generation.")
        return
        
    model = models.Sequential([
        layers.Input(shape=(128, 128, 3)),
        layers.Conv2D(16, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.Conv2D(32, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.Flatten(),
        layers.Dense(32, activation='relu'),
        layers.Dense(3, activation='softmax')
    ])
    
    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
                  
    # Ensure models directory exists
    os.makedirs('models', exist_ok=True)
    
    model.save('models/cnn_model.h5')
    print("Dummy CNN model saved to models/cnn_model.h5")

if __name__ == "__main__":
    create_and_save_model()
