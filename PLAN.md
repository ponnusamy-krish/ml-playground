# ML Playground: from novice to advanced, visually

A personal lab for learning machine learning by **seeing it, deriving it, then building it**.
Every concept goes through the same loop. You never read about a thing you can't poke at.

---

## 1. The learning loop (every module follows it)

| Step | What you do | Why it matters |
|---|---|---|
| **1. Predict** | A question before any explanation ("If the learning rate doubles, what happens to the loss curve?"). You commit to a guess. | Guessing first makes the answer stick. |
| **1b. Watch** | A narrated animated explainer (Manim, under 6 min) using the same pictures and colours as the explorable. | Words + pictures together beat either alone ([why](docs/how-we-teach.md)). |
| **2. See** | An interactive *explorable* in the browser: sliders, draggable points, live animation. | Builds intuition before any notation. |
| **3. Derive** | The maths step by step. Each symbol is linked to the visual: hover `∂L/∂w` and the arrow on the plot lights up. | Notation stops being scary when it points at something you've already seen. |
| **4. Build** | A reactive notebook: write it **from scratch in NumPy** first, then the one-liner in scikit-learn / PyTorch. | You only really understand what you can build. |
| **5. Break** | Guided experiments that make it fail: bad learning rate, too little data, no normalization. | Debugging instinct is most of practical ML. |
| **6. Check** | 5 quick questions + a **teach-back**: you explain the idea to Claude and Claude probes the gaps. | Pass the check, move on. Fail it, Claude patches the exact gap. |
| **7. Card** | A one-page cheat sheet (formula, picture, code, gotchas) saved to the module. | Your own reference book builds as you go. |

**Speed without losing quality:**
- Each stage starts with an **entry diagnostic**. Ace it and you skip ahead; miss something and only that gap gets taught.
- Modules are built **just in time**, not all upfront, so each one fits your current level and the gaps found in the last check.
- `progress.md` records what you've mastered and where you were shaky, so any future session picks up exactly where you left off.
- At any moment you can say **"show me"** and Claude makes a one-off visual for whatever confused you.

---

## 2. The curriculum map

```mermaid
flowchart LR
  S0[Stage 0<br/>Setup] --> S1
  subgraph S1[Stage 1: Foundations]
    M01[01 What is learning] --> M02[02 Vectors & matrices]
    M02 --> M03[03 Calculus & gradients]
    M03 --> M04[04 Probability & stats]
    M04 --> M05[05 Optimization]
  end
  S1 --> S2
  subgraph S2[Stage 2: Classical ML]
    M06[06 Linear regression] --> M07[07 Logistic regression]
    M07 --> M08[08 Generalization]
    M08 --> M09[09 Trees & ensembles]
    M08 --> M10[10 kNN, SVM, kernels]
    M08 --> M11[11 Unsupervised]
  end
  S2 --> S3
  subgraph S3[Stage 3: Deep learning]
    M12[12 Neurons & MLPs] --> M13[13 Backprop from scratch]
    M13 --> M14[14 Training deep nets]
    M14 --> M15[15 PyTorch for real]
    M15 --> M16[16 CNNs]
    M15 --> M17[17 Sequences & embeddings]
  end
  S3 --> S4
  subgraph S4[Stage 4: Modern & advanced]
    M18[18 Attention & Transformers] --> M19[19 LLMs: tokens to sampling]
    M19 --> M20[20 Fine-tuning & LoRA]
    M18 --> M21[21 Generative: VAE, GAN, diffusion]
    M18 --> M22[22 Contrastive & retrieval]
    M23[23 Reinforcement learning]
    M19 --> M24[24 Interpretability]
    M25[25 ML engineering]
  end
```

Rough time at a steady pace (8 to 12 h/week): **Stage 1 ≈ 3 weeks, Stage 2 ≈ 4 weeks, Stage 3 ≈ 5 weeks, Stage 4 ≈ 8 weeks.** About 5 months total, less if diagnostics let you skip.

---

### Stage 0: Set up the playground (1 session)

- Python env with `uv` (pinned to a Python version PyTorch supports), PyTorch with CUDA for your **RTX 5060 Ti 16 GB** (Blackwell needs CUDA 12.8+ builds), NumPy, scikit-learn, marimo, Plotly.
- The web **hub**: a local site listing every module, its explorables, your progress.
- `CLAUDE.md` with the tutoring rules, so every future Claude session teaches the same way.
- A GPU smoke test: train a tiny net and watch the loss fall live.

---

### Stage 1: Foundations (the tools everything else uses)

| # | Module | You will *see* | You will *derive* | You will *build* |
|---|---|---|---|---|
| 01 | **What is learning?** | Drag a line through points; squared errors drawn as actual squares that shrink as you fit | Loss = average squared error | A fitter that searches for the best line by brute force |
| 02 | **Vectors & matrices** | A grid being bent by a matrix; dot product as a shadow (projection); determinant as area | Matrix × vector, matrix × matrix as composition, eigenvectors as "directions that don't turn" | Image transforms with matrices |
| 03 | **Calculus & gradients** | Tangent line riding a curve; gradient arrows on a contour map; a computation graph with values flowing | Derivative, partial derivative, gradient, **chain rule** | Numerical vs analytic gradient checker |
| 04 | **Probability & statistics** | Sampling histograms converging; Bayes as overlapping areas; Gaussians you stretch | Expectation, variance, Bayes, **maximum likelihood → why MSE and cross-entropy exist** | Coin and dice simulators, MLE fitter |
| 05 | **Optimization** | A ball rolling down 2D loss landscapes; plain GD vs momentum vs Adam racing; learning-rate slider that makes it explode | Update rules for GD, SGD, momentum, Adam | All four optimizers from scratch, compared on the same surface |

**Capstone 1:** predict house prices with only NumPy, your own gradient descent, and your own plots.

---

### Stage 2: Classical machine learning

| # | Module | You will *see* | You will *derive* | You will *build* |
|---|---|---|---|---|
| 06 | **Linear regression** | Least squares as projecting onto a plane; GD path vs one-shot closed-form answer | Normal equation, gradient of MSE | From scratch, then `sklearn` |
| 07 | **Logistic regression & classification** | Sigmoid squashing; decision boundary moving as weights change; confusion matrix and ROC curve tracing as you slide the threshold | Cross-entropy gradient, precision/recall/F1/AUC | Spam classifier |
| 08 | **Generalization** | A polynomial overfitting as degree rises; train vs validation curves splitting; L1 diamond vs L2 circle | Bias-variance decomposition, regularization | Cross-validation from scratch |
| 09 | **Trees & ensembles** | A tree carving the plane split by split; a forest voting; boosting fitting residuals one tree at a time | Entropy, Gini, information gain, gradient boosting as GD in function space | Decision tree from scratch, then XGBoost/LightGBM on tabular data |
| 10 | **kNN, SVM, kernels** | kNN boundaries as k changes; the widest-margin street; points lifted into 3D where a plane separates them | Margin maximization, the kernel trick | kNN from scratch, SVM with `sklearn` |
| 11 | **Unsupervised learning** | k-means centroids hopping; EM soft-assigning; PCA finding the axis of most spread; t-SNE/UMAP and their traps | k-means objective, EM, PCA via eigen/SVD | Clustering + PCA on real images |

**Capstone 2:** a Kaggle-style tabular problem end to end: clean, explore, baseline, tune, explain results.

---

### Stage 3: Deep learning

| # | Module | You will *see* | You will *derive* | You will *build* |
|---|---|---|---|---|
| 12 | **Neurons & MLPs** | Stack ReLUs by hand to draw any function; a network bending space until classes separate | Forward pass, why non-linearity matters | MLP forward pass in NumPy |
| 13 | **Backprop from scratch** | Gradients flowing backwards through a live computation graph, node by node | Backprop as the chain rule, repeated | **Your own tiny autograd engine** and a neural net trained with it |
| 14 | **Training deep nets** | Activation histograms dying or exploding with bad init; batchnorm fixing them; dropout masks; LR schedules | Xavier/He init, normalization, dropout | A diagnostics dashboard for any training run |
| 15 | **PyTorch for real** | Your own autograd vs PyTorch side by side; GPU vs CPU speed race | Tensors, `autograd`, `nn.Module`, mixed precision | Training loop template you'll reuse forever |
| 16 | **CNNs** | A kernel sliding over an image; feature maps per layer; receptive fields growing; what filters learned; saliency maps | Convolution, pooling, parameter sharing | MNIST → CIFAR-10 classifier on your GPU |
| 17 | **Sequences & embeddings** | Word vectors in 2D (king − man + woman); an RNN unrolled; gradients vanishing through time | Embeddings, RNN/LSTM equations, vanishing gradients | Character-level RNN that writes text |

**Capstone 3:** an image classifier on your own photo dataset, with transfer learning and an error-analysis gallery.

---

### Stage 4: Modern & advanced

| # | Module | You will *see* | You will *derive* | You will *build* |
|---|---|---|---|---|
| 18 | **Attention & Transformers** | Attention heatmaps as you type; Q·K as similarity; positional encodings as waves; a transformer block dissected | Scaled dot-product attention, multi-head, residual stream | **A small GPT trained from scratch on your GPU** |
| 19 | **LLMs: tokens to sampling** | BPE merging pairs live; temperature / top-k / top-p sliders reshaping the next-token distribution; scaling-law curves | BPE, sampling maths, scaling laws, KV cache | Your own tokenizer + text generation playground |
| 20 | **Fine-tuning & adaptation** | LoRA as a thin low-rank update on a big matrix; loss curves for full vs LoRA fine-tune | Low-rank decomposition, instruction tuning, RLHF / DPO ideas | LoRA fine-tune of a small open model on 16 GB |
| 21 | **Generative models** | VAE latent space you walk through; GAN generator vs discriminator tug-of-war; diffusion denoising step by step | ELBO, GAN objective, diffusion forward/reverse process | Tiny diffusion model that generates images |
| 22 | **Contrastive learning & retrieval** | CLIP pulling image/text pairs together; embedding search in a 2D map | Contrastive (InfoNCE) loss, vector similarity search | Semantic search / RAG over your own notes |
| 23 | **Reinforcement learning** | Agent in a gridworld; Q-values painting the map; bandits exploring vs exploiting | Bellman equation, Q-learning, policy gradients | Agent that learns to play a small game |
| 24 | **Interpretability** | Neurons that fire on concepts; activation patching flipping an answer; sparse-autoencoder features | Probing, patching, SAEs | Interpret the GPT you built in module 18 |
| 25 | **ML engineering** | Experiment dashboards; a model behind an API | Evaluation design, data leakage, monitoring | Ship one of your models as a small web app |

**Final capstone:** pick one problem you care about and take it from data to deployed model, with a write-up explaining every choice.

---

## 3. How the playground is laid out

```
machine_learning_env/
├── PLAN.md               ← this file
├── CLAUDE.md             ← how Claude tutors here (the loop, your level, conventions)
├── progress.md           ← mastered / shaky / next up (updated after every check)
├── pyproject.toml        ← uv-managed Python env (PyTorch + CUDA, NumPy, sklearn, marimo)
├── hub/                  ← local web app: module index + all browser explorables
│   ├── src/              ← shared design system + widgets (maths, plots, quizzes)
│   └── modules/01-what-is-learning/   ← one page per module
├── modules/
│   └── 01-what-is-learning/
│       ├── notebook.py   ← marimo notebook (Build + Break steps)
│       ├── check.md      ← questions, your answers, teach-back notes
│       └── card.md       ← cheat sheet
├── lib/                  ← shared Python helpers (plots, datasets, training loop)
└── data/                 ← downloaded datasets (git-ignored)
```

**Why these tools**

- **Browser explorables (hub):** smooth 60 fps interaction for intuition (dragging, animating), with KaTeX for the maths. Runs offline at `localhost`.
- **marimo notebooks** instead of classic Jupyter: they are *reactive* (move a slider, every dependent cell reruns), stored as plain `.py` files, and can't get into a stale hidden state. Jupyter still works if you prefer it.
- **Your GPU** turns stages 3 and 4 from "watch a demo" into "train it yourself": a small GPT, a diffusion model and a LoRA fine-tune all fit in 16 GB.
- **git** so you can see your own progress and roll back experiments.

---

## 4. How a session with Claude works

1. Say **"start module 03"** (or "next"). Claude reads `progress.md`, runs the diagnostic if it's a new stage, then builds that module's explorable, maths page and notebook.
2. You go through Predict → See → Derive → Build → Break, asking anything along the way.
3. You do the Check and teach-back. Claude updates `progress.md` with what's solid and what to revisit.
4. Every few modules, a short **spaced review**: mixed questions from earlier modules, so foundations don't fade.

---

## 5. Status

- **Stage 0: done.** Python 3.13 + PyTorch 2.14 (CUDA 13) via `uv`, hub, `CLAUDE.md`, `progress.md`, `lib/gpu_check.py`.
- **Module 01: built.** Hub page `hub/modules/01-what-is-learning/`, notebook and card in `modules/01-what-is-learning/`.
- Next modules are built one at a time, on request ("build module 02").
