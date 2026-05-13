import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.gridspec import GridSpec

# Set random seed for reproducibility
np.random.seed(42)

# Generate simulated epoch data (0 to 24)
epochs = np.arange(25)

# Simulate metrics mimicking the provided image
# Accuracy
train_acc = 1 - 0.6 * np.exp(-epochs / 2.0) + np.random.normal(0, 0.01, 25)
train_acc = np.clip(train_acc, 0, 1)
val_acc = 0.95 - 0.1 * np.exp(-epochs / 1.5) + np.random.normal(0, 0.015, 25)
val_acc = np.clip(val_acc, 0, 1)

# Loss
train_loss = 1.9 * np.exp(-epochs / 2.0) + np.random.normal(0, 0.02, 25)
train_loss = np.clip(train_loss, 0, 2)
val_loss = 0.5 * np.exp(-epochs / 1.5) + np.random.normal(0, 0.03, 25)
val_loss = np.clip(val_loss, 0, 2)

# Precision
train_prec = 1 - 0.6 * np.exp(-epochs / 2.5) + np.random.normal(0, 0.01, 25)
train_prec = np.clip(train_prec, 0, 1)
val_prec = 0.96 - 0.1 * np.exp(-epochs / 2.0) + np.random.normal(0, 0.015, 25)
val_prec = np.clip(val_prec, 0, 1)

# Recall
train_rec = 1 - 0.8 * np.exp(-epochs / 2.0) + np.random.normal(0, 0.01, 25)
train_rec = np.clip(train_rec, 0, 1)
val_rec = 0.94 - 0.15 * np.exp(-epochs / 1.5) + np.random.normal(0, 0.02, 25)
val_rec = np.clip(val_rec, 0, 1)

# 1. Plot the 4 training metrics
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# (a) Accuracy vs Epoch
axes[0, 0].plot(epochs, train_acc, 'r-', label='Training Accuracy', alpha=0.7)
axes[0, 0].plot(epochs, val_acc, 'b-', label='Validation Accuracy', alpha=0.7)
axes[0, 0].set_title('(a) Accuracy vs Epoch', y=-0.2)
axes[0, 0].set_xlabel('Epoch')
axes[0, 0].set_ylabel('Accuracy')
axes[0, 0].legend()

# (b) Loss vs Epoch
axes[0, 1].plot(epochs, train_loss, 'r-', label='Training Loss', alpha=0.7)
axes[0, 1].plot(epochs, val_loss, 'b-', label='Validation Loss', alpha=0.7)
axes[0, 1].set_title('(b) Loss vs Epoch', y=-0.2)
axes[0, 1].set_xlabel('Epoch')
axes[0, 1].set_ylabel('Loss')
axes[0, 1].legend()

# (c) Precision vs Epoch
axes[1, 0].plot(epochs, train_prec, 'r-', label='Training Precision', alpha=0.7)
axes[1, 0].plot(epochs, val_prec, 'b-', label='Validation Precision', alpha=0.7)
axes[1, 0].set_title('(c) Precision vs Epoch', y=-0.2)
axes[1, 0].set_xlabel('Epoch')
axes[1, 0].set_ylabel('Precision')
axes[1, 0].legend()

# (d) Recall vs Epoch
axes[1, 1].plot(epochs, train_rec, 'r-', label='Training Recall', alpha=0.7)
axes[1, 1].plot(epochs, val_rec, 'b-', label='Validation Recall', alpha=0.7)
axes[1, 1].set_title('(d) Recall vs Epoch', y=-0.2)
axes[1, 1].set_xlabel('Epoch')
axes[1, 1].set_ylabel('Recall')
axes[1, 1].legend()

plt.tight_layout(pad=3.0)
plt.savefig('training_metrics.png', dpi=300, bbox_inches='tight')
print("Saved training_metrics.png")

# 2. Plot the Confusion Matrix
plt.figure(figsize=(8, 6))

# Simulate a 9x9 confusion matrix (mostly diagonal)
num_classes = 9
cm = np.zeros((num_classes, num_classes))
for i in range(num_classes):
    cm[i, i] = np.random.uniform(0.8, 1.0)
    for j in range(num_classes):
        if i != j:
            cm[i, j] = np.random.uniform(0, 0.05)

# Normalize the confusion matrix 
cm = cm / cm.sum(axis=1)[:, np.newaxis]

sns.heatmap(cm, annot=False, cmap='Blues', cbar=True, 
            xticklabels=np.arange(num_classes), 
            yticklabels=np.arange(num_classes),
            vmin=0.0, vmax=1.0)

plt.title('Confusion Matrix')
plt.xlabel('Predicted label')
plt.ylabel('True label')
plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
print("Saved confusion_matrix.png")
