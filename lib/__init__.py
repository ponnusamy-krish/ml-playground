"""Shared helpers for the ML playground notebooks."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Colours that match the hub's design system, so notebook plots and web pages agree.
COLORS = {
    "model": "#2563eb",   # the model / prediction
    "error": "#e5580c",   # residuals, errors, loss
    "best": "#15924a",    # optimum
    "param": "#7c3aed",   # parameters
    "data": "#1c1c1e",    # data points
    "muted": "#8a8a90",
}


def device():
    """Best available torch device ('cuda' on this machine)."""
    import torch

    return torch.device("cuda" if torch.cuda.is_available() else "cpu")
