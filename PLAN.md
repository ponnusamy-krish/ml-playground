# ML Playground: from complete beginner to advanced, visually

A personal lab for learning machine learning by **seeing it, understanding why, then directing AI to build it**.
You need no maths beyond adding and multiplying to start, and you never have to type code.

---

## 1. Two decisions that shape everything

**Beginner first, "why" first.** Every idea starts with the problem it solves. Then a picture,
then real numbers, and only then the symbol. No word is used before it has been explained.

**You direct, AI types.** AI now writes most routine code, so this course doesn't train typing or syntax.
It trains the part that stays yours:

| Skill | What it means | Why it stays yours |
|---|---|---|
| **Ask** | Say clearly what you want, with which data, and how you'll know it worked | AI builds what you ask for, not what you meant |
| **Read** | Follow what a short piece of code does, in plain English | You can't approve what you can't follow |
| **Check** | Test it with a case where you already know the answer | Wrong ML code usually runs without any error |
| **Judge** | Decide if the result makes sense and is good enough to use | The computer never notices that 160 out of 100 is silly |

This is why the maths stays in the course: understanding is what lets you catch a confident wrong answer.

### The learning loop (every module follows it)

| Step | What you do | Why it matters |
|---|---|---|
| **1. Predict** | Answer a question using common sense, before any explanation. | Guessing first makes the answer stick. |
| **2. Watch** | A narrated animated video, about 10 minutes, with chapters and pause points. | Words and pictures together beat either alone ([research](docs/how-we-teach.md)). |
| **3. See** | Play with the same pictures: drag, slide, click. | You feel the idea before it gets a name. |
| **4. Maths** | Do it once with 3 real numbers, then see the same thing in symbols. Hover a symbol and the picture lights up. | Symbols are shorthand for something you already did. |
| **5. Build with AI** | Give Claude a clear request, read what it wrote, test it, spot planted mistakes. | This is how ML work is done now. |
| **6. Break** | Make it fail on purpose. | Knowing how it fails is how you catch it failing. |
| **7. Check** | 5 questions, then explain the idea back to Claude in your own words. | Pass and move on, or get exactly the gap filled. |
| **8. Card** | A one-page cheat sheet: idea, picture, prompt to reuse, warning signs. | Your own reference book builds as you go. |

**Speed without losing quality:**
- Each stage starts with a **short check of what you already know**, so you can skip ahead.
- Modules are built **just in time**, so each one fits your level and the gaps found in the last check.
- `progress.md` records where you are, so any future session picks up exactly there.
- At any moment, say **"show me"** and Claude makes a quick visual for whatever confused you.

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

Rough time at a steady pace (8 to 12 h/week): **Stage 1 ≈ 3 weeks, Stage 2 ≈ 4 weeks, Stage 3 ≈ 5 weeks, Stage 4 ≈ 8 weeks.** About 5 months total. It's a rough guess: go at your own pace.

---

### Stage 0: Set up the playground (1 session)

- Python env with `uv` (pinned to a Python version PyTorch supports), PyTorch with CUDA for your **RTX 5060 Ti 16 GB** (Blackwell needs CUDA 12.8+ builds), NumPy, scikit-learn, marimo, Plotly.
- The web **hub**: a local site listing every module, its explorables, your progress.
- `CLAUDE.md` with the tutoring rules, so every future Claude session teaches the same way.
- A GPU smoke test: train a tiny net and watch the loss fall live.

---

### Stage 1: Foundations (the tools everything else uses)

| # | Module | You will *see* | You will *understand* | You will *direct AI to build, then check* |
|---|---|---|---|---|
| 01 | **What is learning?** | Drag a line through points; squared errors drawn as actual squares that shrink as you fit | Loss = average squared error | A program that finds the best line, plus three versions with a hidden mistake to catch |
| 02 | **Vectors & matrices** | A grid being bent by a matrix; dot product as a shadow (projection); determinant as area | Matrix × vector, matrix × matrix as composition, eigenvectors as "directions that don't turn" | A movie recommender, and one matrix that reads handwritten digits |
| 03 | **Calculus & gradients** | Tangent line riding a curve; gradient arrows on a contour map; a computation graph with values flowing | Derivative, partial derivative, gradient, **chain rule** | Module 01's line trained with slopes, checked in three ways: a nudge, the chain rule and PyTorch |
| 04 | **Probability & statistics** | Sampling histograms converging; Bayes as overlapping areas; Gaussians you stretch | Expectation, variance, Bayes, **maximum likelihood → why MSE and cross-entropy exist** | Coin and dice simulators, MLE fitter |
| 05 | **Optimization** | A ball rolling down 2D loss landscapes; plain GD vs momentum vs Adam racing; learning-rate slider that makes it explode | Update rules for GD, SGD, momentum, Adam | All four optimizers racing on the same surface; you predict the winner first |

**Capstone 1:** direct Claude to build a house-price predictor. You write the request, choose the checks, and find at least one thing wrong with the first version.

---

### Stage 2: Classical machine learning

| # | Module | You will *see* | You will *understand* | You will *direct AI to build, then check* |
|---|---|---|---|---|
| 06 | **Linear regression** | Least squares as projecting onto a plane; GD path vs one-shot closed-form answer | Normal equation, gradient of MSE A from-scratch version and a library version; you check that they agree |
| 07 | **Logistic regression & classification** | Sigmoid squashing; decision boundary moving as weights change; confusion matrix and ROC curve tracing as you slide the threshold | Cross-entropy gradient, precision/recall/F1/AUC | Spam classifier |
| 08 | **Generalization** | A polynomial overfitting as degree rises; train vs validation curves splitting; L1 diamond vs L2 circle | Bias-variance decomposition, regularization | A fair test for any model, and a rigged one to expose |
| 09 | **Trees & ensembles** | A tree carving the plane split by split; a forest voting; boosting fitting residuals one tree at a time | Entropy, Gini, information gain, gradient boosting as GD in function space | A small readable decision tree, then XGBoost/LightGBM on tabular data |
| 10 | **kNN, SVM, kernels** | kNN boundaries as k changes; the widest-margin street; points lifted into 3D where a plane separates them | Margin maximization, the kernel trick | A readable kNN, then an SVM with `sklearn` |
| 11 | **Unsupervised learning** | k-means centroids hopping; EM soft-assigning; PCA finding the axis of most spread; t-SNE/UMAP and their traps | k-means objective, EM, PCA via eigen/SVD | Clustering + PCA on real images |

**Capstone 2:** a Kaggle-style table problem from start to finish. Claude does the coding; you set the goal, the baseline and the fair test, and defend every choice.

---

### Stage 3: Deep learning

| # | Module | You will *see* | You will *understand* | You will *direct AI to build, then check* |
|---|---|---|---|---|
| 12 | **Neurons & MLPs** | Stack ReLUs by hand to draw any function; a network bending space until classes separate | Forward pass, why non-linearity matters | A tiny network small enough to check by hand |
| 13 | **Backprop from scratch** | Gradients flowing backwards through a live computation graph, node by node | Backprop as the chain rule, repeated | **A tiny autograd engine** (about 100 lines you can read end to end) and a network trained with it |
| 14 | **Training deep nets** | Activation histograms dying or exploding with bad init; batchnorm fixing them; dropout masks; LR schedules | Xavier/He init, normalization, dropout | A diagnostics dashboard for any training run |
| 15 | **PyTorch for real** | The tiny autograd vs PyTorch side by side; GPU vs CPU speed race | Tensors, `autograd`, `nn.Module`, mixed precision | A training template, and a checklist for reviewing any AI-written one |
| 16 | **CNNs** | A kernel sliding over an image; feature maps per layer; receptive fields growing; what filters learned; saliency maps | Convolution, pooling, parameter sharing | MNIST → CIFAR-10 classifier on your GPU |
| 17 | **Sequences & embeddings** | Word vectors in 2D (king − man + woman); an RNN unrolled; gradients vanishing through time | Embeddings, RNN/LSTM equations, vanishing gradients | Character-level RNN that writes text |

**Capstone 3:** an image classifier on your own photos. You review the mistakes gallery and tell Claude what to change and why.

---

### Stage 4: Modern & advanced

| # | Module | You will *see* | You will *understand* | You will *direct AI to build, then check* |
|---|---|---|---|---|
| 18 | **Attention & Transformers** | Attention heatmaps as you type; Q·K as similarity; positional encodings as waves; a transformer block dissected | Scaled dot-product attention, multi-head, residual stream | **A small GPT trained from scratch on your GPU** |
| 19 | **LLMs: tokens to sampling** | BPE merging pairs live; temperature / top-k / top-p sliders reshaping the next-token distribution; scaling-law curves | BPE, sampling maths, scaling laws, KV cache | A tokenizer + text generation playground |
| 20 | **Fine-tuning & adaptation** | LoRA as a thin low-rank update on a big matrix; loss curves for full vs LoRA fine-tune | Low-rank decomposition, instruction tuning, RLHF / DPO ideas | LoRA fine-tune of a small open model on 16 GB |
| 21 | **Generative models** | VAE latent space you walk through; GAN generator vs discriminator tug-of-war; diffusion denoising step by step | ELBO, GAN objective, diffusion forward/reverse process | Tiny diffusion model that generates images |
| 22 | **Contrastive learning & retrieval** | CLIP pulling image/text pairs together; embedding search in a 2D map | Contrastive (InfoNCE) loss, vector similarity search | Semantic search / RAG over your own notes |
| 23 | **Reinforcement learning** | Agent in a gridworld; Q-values painting the map; bandits exploring vs exploiting | Bellman equation, Q-learning, policy gradients | Agent that learns to play a small game |
| 24 | **Interpretability** | Neurons that fire on concepts; activation patching flipping an answer; sparse-autoencoder features | Probing, patching, SAEs | Tools that look inside the GPT from module 18 |
| 25 | **ML engineering** | Experiment dashboards; a model behind an API | Evaluation design, data leakage, monitoring | One of your models as a small web app, built by several AI agents that you brief and review |

**Final capstone:** pick one problem you care about and take it from data to deployed model. AI writes the code; you write the brief, the tests and the one-page explanation of every choice.

### How your AI-directing skill grows

| Stage | By the end you can... |
|---|---|
| 1 | Ask for one small program, read it line by line, and test it with an answer you worked out yourself |
| 2 | Set a fair test and a baseline, and catch a result that is too good to be true (data leakage) |
| 3 | Read training curves, say what's wrong, and tell AI which one thing to change next |
| 4 | Brief several agents on a bigger project, review their work, and decide whether to ship it |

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
│       ├── notebook.py   ← marimo notebook (the "Build with AI" lab: read, check, spot the bug)
│       └── card.md       ← cheat sheet
├── lib/                  ← shared Python helpers (plots, datasets, training loop)
└── data/                 ← downloaded datasets (git-ignored)
```

**Why these tools**

- **Browser explorables (hub):** smooth 60 fps interaction for intuition (dragging, animating), with KaTeX for the maths. Runs offline at `localhost`.
- **marimo notebooks**: move a slider and everything updates. They are plain `.py` files, so Claude can edit one while you have it open and you see the change appear.
- **Your GPU** turns stages 3 and 4 from "watch a demo" into "train it yourself": a small GPT, a diffusion model and a LoRA fine-tune all fit in 16 GB.
- **git** so you can see your own progress and roll back experiments.

---

## 4. How a session with Claude works

1. Say **"start module 03"** (or "next"). Claude reads `progress.md`, checks what you already know if it's a new stage, then builds that module's video, page and AI lab.
2. You go through the 8 steps, asking anything along the way. For Build, you paste a request to Claude, then check what comes back.
3. You do the Check and teach-back. Claude updates `progress.md` with what's solid and what to revisit.
4. Every few modules, a short **spaced review**: mixed questions from earlier modules, so foundations don't fade.

---

## 5. Status

- **Stage 0: done.** Python 3.13 + PyTorch 2.14 (CUDA 13) via `uv`, hub, `CLAUDE.md`, `progress.md`, `lib/gpu_check.py`.
- **Module 01: built** (second version: beginner-friendly, about 10 minutes of video, no hand-coding). Hub page `hub/modules/01-what-is-learning/`, notebook and card in `modules/01-what-is-learning/`.
- **Module 02: built.** Two videos (vectors, matrices), hub page `hub/modules/02-vectors-matrices/`, lab and card in `modules/02-vectors-matrices/`.
- **Module 03: built.** Two videos (slopes, gradients and the chain rule), hub page `hub/modules/03-calculus-gradients/`, lab and card in `modules/03-calculus-gradients/`.
- Next modules are built one at a time, on request ("build module 02").
