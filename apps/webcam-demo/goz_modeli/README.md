# ResNet-50 weights

The weights are not distributed with this repository. Download them here:

```bash
curl -L https://download.pytorch.org/models/resnet50-0676ba61.pth -o apps/webcam-demo/goz_modeli/resnet50-0676ba61.pth
```

The file (about 98 MB) is torchvision's ImageNet-trained ResNet-50 (BSD-3-Clause, see `NOTICE.md`). It is loaded with `torch.load(weights_only=True)` only.
