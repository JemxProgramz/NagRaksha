#!/usr/bin/env python3
"""
Toy GPU training script - validates GPU works with a tiny model/dataset.
Run this first to confirm CUDA setup before full training.
"""
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np

def test_gpu():
    print("=" * 50)
    print("GPU TOY TRAINING TEST")
    print("=" * 50)
    
    # Check CUDA
    print(f"PyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"CUDA version: {torch.version.cuda}")
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        device = torch.device("cuda")
    else:
        print("Using CPU")
        device = torch.device("cpu")
    
    # Tiny synthetic dataset
    n_samples = 1000
    n_features = 224 * 224 * 3  # Flattened image
    n_classes = 7
    
    X = torch.randn(n_samples, 3, 224, 224)
    y = torch.randint(0, n_classes, (n_samples,))
    
    dataset = TensorDataset(X, y)
    loader = DataLoader(dataset, batch_size=32, shuffle=True)
    
    # Tiny model (1 conv layer + linear)
    class TinyModel(nn.Module):
        def __init__(self, num_classes=7):
            super().__init__()
            self.conv = nn.Conv2d(3, 16, 3, padding=1)
            self.pool = nn.AdaptiveAvgPool2d((1, 1))
            self.fc = nn.Linear(16, num_classes)
        
        def forward(self, x):
            x = torch.relu(self.conv(x))
            x = self.pool(x).view(x.size(0), -1)
            return self.fc(x)
    
    model = TinyModel(n_classes).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=1e-3)
    
    print(f"\nModel params: {sum(p.numel() for p in model.parameters()):,}")
    print(f"Device: {device}")
    print("\nTraining for 3 epochs...")
    
    model.train()
    for epoch in range(3):
        total_loss = 0
        correct = 0
        total = 0
        
        for batch_x, batch_y in loader:
            batch_x, batch_y = batch_x.to(device), batch_y.to(device)
            
            optimizer.zero_grad()
            outputs = model(batch_x)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            _, predicted = outputs.max(1)
            correct += predicted.eq(batch_y).sum().item()
            total += batch_y.size(0)
        
        acc = 100. * correct / total
        print(f"Epoch {epoch+1}: Loss={total_loss/len(loader):.4f}, Acc={acc:.2f}%")
    
    # Test inference speed
    model.eval()
    dummy = torch.randn(1, 3, 224, 224).to(device)
    
    import time
    with torch.no_grad():
        # Warmup
        for _ in range(10):
            _ = model(dummy)
        
        # Timed
        start = time.time()
        for _ in range(100):
            _ = model(dummy)
        elapsed = time.time() - start
    
    print(f"\nInference: {elapsed/100*1000:.2f} ms per image (batch=1)")
    print(f"Throughput: {100/elapsed:.1f} FPS")
    
    if torch.cuda.is_available():
        print(f"GPU memory allocated: {torch.cuda.memory_allocated()/1e6:.1f} MB")
        print(f"GPU memory reserved: {torch.cuda.memory_reserved()/1e6:.1f} MB")
    
    print("\n✅ GPU test PASSED" if torch.cuda.is_available() else "\n⚠️ GPU not available - using CPU")
    return torch.cuda.is_available()

if __name__ == "__main__":
    test_gpu()