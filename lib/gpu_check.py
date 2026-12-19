"""GPU smoke test: is CUDA working, how fast is it, can we train something?

Run:  uv run python lib/gpu_check.py
"""

import math
import time

import torch
from torch import nn


def bar(value, max_value, width=40):
    n = int(width * min(1.0, value / max_value))
    return "#" * n + "." * (width - n)


def spirals(n_per_class=1000, classes=3, device="cpu"):
    """Interleaved spiral arms: a dataset no straight line can separate."""
    xs, ys = [], []
    for c in range(classes):
        r = torch.linspace(0.05, 1, n_per_class)
        t = torch.linspace(c * 4, (c + 1) * 4, n_per_class) + torch.randn(n_per_class) * 0.2
        xs.append(torch.stack([r * torch.sin(t), r * torch.cos(t)], 1))
        ys.append(torch.full((n_per_class,), c))
    return torch.cat(xs).to(device), torch.cat(ys).to(device)


def main():
    print("=" * 60)
    print(f"PyTorch {torch.__version__}")
    if not torch.cuda.is_available():
        print("CUDA is NOT available: running on CPU only.")
        dev = torch.device("cpu")
    else:
        dev = torch.device("cuda")
        p = torch.cuda.get_device_properties(0)
        print(f"GPU: {p.name}  |  {p.total_memory / 2**30:.1f} GB  |  compute capability {p.major}.{p.minor}")
    print("=" * 60)

    # 1. Speed: one big matrix multiply on CPU vs GPU
    n = 4096
    a, b = torch.randn(n, n), torch.randn(n, n)
    t = time.perf_counter(); a @ b; cpu = time.perf_counter() - t
    print(f"\n4096x4096 matrix multiply   CPU: {cpu * 1000:7.1f} ms")
    if dev.type == "cuda":
        ag, bg = a.to(dev), b.to(dev)
        ag @ bg; torch.cuda.synchronize()  # warm-up
        t = time.perf_counter()
        for _ in range(10):
            ag @ bg
        torch.cuda.synchronize()
        gpu = (time.perf_counter() - t) / 10
        tflops = 2 * n**3 / gpu / 1e12
        print(f"                            GPU: {gpu * 1000:7.1f} ms   ({cpu / gpu:.0f}x faster, {tflops:.1f} TFLOP/s fp32)")

    # 2. Learning: a small network learns to separate three spirals
    torch.manual_seed(0)
    X, y = spirals(device=dev)
    model = nn.Sequential(nn.Linear(2, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 3)).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    loss_fn = nn.CrossEntropyLoss()
    print(f"\nTraining a 2-layer network on {len(X)} spiral points (loss should fall):")
    first = None
    t = time.perf_counter()
    for step in range(1, 1501):
        loss = loss_fn(model(X), y)
        opt.zero_grad(); loss.backward(); opt.step()
        first = first or loss.item()
        if step in (1, 25, 50, 100, 200, 400, 800, 1500):
            acc = (model(X).argmax(1) == y).float().mean().item()
            print(f"  step {step:5d}  loss {loss.item():.3f}  {bar(loss.item(), first)}  accuracy {acc:6.1%}")
    secs = time.perf_counter() - t
    acc = (model(X).argmax(1) == y).float().mean().item()
    print(f"\nDone in {secs:.1f} s. Final accuracy {acc:.1%} (chance would be {1 / 3:.0%}).")
    print("OK: the playground is ready." if acc > 0.9 else "Accuracy lower than expected; tell Claude.")


if __name__ == "__main__":
    main()
