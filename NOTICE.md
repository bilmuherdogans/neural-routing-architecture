# Third-party notices

- **ResNet-50 weights** (`resnet50-0676ba61.pth`, not included; downloaded by the user) — from [torchvision](https://github.com/pytorch/vision), BSD-3-Clause License. Architecture: He, K., Zhang, X., Ren, S. and Sun, J. (2016), *Deep residual learning for image recognition*, CVPR.
- **COBWEB/CLASSIT** (`src/comparison/cobweb.py`) — an independent implementation written for this project following Fisher (1987) and Gennari, Langley and Fisher (1989). It was cross-checked against the `concept_formation` package (0.3.9), which is *not* included.
- **HNSW** (`src/comparison/hnsw.py`) — an independent implementation written for this project following Malkov and Yashunin (2020). It was cross-checked against `faiss-cpu` (1.16.0), which is *not* included.
- Python dependencies (NumPy, SciPy, Matplotlib, pytest, PyTorch, torchvision, Pillow) are installed by the user and are under their own licenses.
