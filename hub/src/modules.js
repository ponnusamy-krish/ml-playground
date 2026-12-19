// The curriculum. status: "ready" (built), "done" (passed check), "planned" (not built yet).
// Claude updates `status` as modules are built and completed.

export const STAGES = [
  { id: 1, title: "Foundations", blurb: "The tools everything else uses." },
  { id: 2, title: "Classical ML", blurb: "Models that still win on tabular data." },
  { id: 3, title: "Deep learning", blurb: "Neural nets, from your own autograd to CNNs." },
  { id: 4, title: "Modern & advanced", blurb: "Transformers, LLMs, generative models, RL." },
];

export const MODULES = [
  { id: "01-what-is-learning", num: 1, stage: 1, status: "ready", title: "What is learning?", blurb: "Fit a line by hand. Loss, parameters, and the landscape you search." },
  { id: "02-vectors-matrices", num: 2, stage: 1, status: "planned", title: "Vectors & matrices", blurb: "Matrices as transformations of space. Dot products as shadows." },
  { id: "03-calculus-gradients", num: 3, stage: 1, status: "planned", title: "Calculus & gradients", blurb: "Slopes, gradients on contour maps, and the chain rule." },
  { id: "04-probability", num: 4, stage: 1, status: "planned", title: "Probability & statistics", blurb: "Distributions, Bayes, and why MSE and cross-entropy exist." },
  { id: "05-optimization", num: 5, stage: 1, status: "planned", title: "Optimization", blurb: "Race GD, momentum and Adam down loss landscapes." },

  { id: "06-linear-regression", num: 6, stage: 2, status: "planned", title: "Linear regression", blurb: "Least squares as projection. Closed form vs gradient descent." },
  { id: "07-logistic-regression", num: 7, stage: 2, status: "planned", title: "Logistic regression", blurb: "Sigmoids, decision boundaries, ROC curves." },
  { id: "08-generalization", num: 8, stage: 2, status: "planned", title: "Generalization", blurb: "Overfitting, bias-variance, regularization, cross-validation." },
  { id: "09-trees-ensembles", num: 9, stage: 2, status: "planned", title: "Trees & ensembles", blurb: "Trees carving space, forests voting, boosting residuals." },
  { id: "10-knn-svm-kernels", num: 10, stage: 2, status: "planned", title: "kNN, SVM, kernels", blurb: "Margins and the kernel trick, visually." },
  { id: "11-unsupervised", num: 11, stage: 2, status: "planned", title: "Unsupervised learning", blurb: "k-means, EM, PCA, and t-SNE's traps." },

  { id: "12-neurons-mlps", num: 12, stage: 3, status: "planned", title: "Neurons & MLPs", blurb: "Stack ReLUs to draw any function." },
  { id: "13-backprop", num: 13, stage: 3, status: "planned", title: "Backprop from scratch", blurb: "Build your own autograd engine." },
  { id: "14-training-deep-nets", num: 14, stage: 3, status: "planned", title: "Training deep nets", blurb: "Init, normalization, dropout, LR schedules." },
  { id: "15-pytorch", num: 15, stage: 3, status: "planned", title: "PyTorch for real", blurb: "Tensors, autograd, GPU training loops." },
  { id: "16-cnns", num: 16, stage: 3, status: "planned", title: "CNNs", blurb: "Convolutions, feature maps, what filters learn." },
  { id: "17-sequences-embeddings", num: 17, stage: 3, status: "planned", title: "Sequences & embeddings", blurb: "Word vectors, RNNs, vanishing gradients." },

  { id: "18-transformers", num: 18, stage: 4, status: "planned", title: "Attention & Transformers", blurb: "Train a small GPT from scratch on your GPU." },
  { id: "19-llms", num: 19, stage: 4, status: "planned", title: "LLMs: tokens to sampling", blurb: "BPE, temperature, top-p, scaling laws." },
  { id: "20-fine-tuning", num: 20, stage: 4, status: "planned", title: "Fine-tuning & LoRA", blurb: "Low-rank updates, instruction tuning, DPO." },
  { id: "21-generative", num: 21, stage: 4, status: "planned", title: "Generative models", blurb: "VAEs, GANs, and diffusion step by step." },
  { id: "22-contrastive-retrieval", num: 22, stage: 4, status: "planned", title: "Contrastive & retrieval", blurb: "CLIP, embeddings, RAG over your notes." },
  { id: "23-reinforcement-learning", num: 23, stage: 4, status: "planned", title: "Reinforcement learning", blurb: "Bandits, Q-learning, policy gradients." },
  { id: "24-interpretability", num: 24, stage: 4, status: "planned", title: "Interpretability", blurb: "Probe and patch the GPT you built." },
  { id: "25-ml-engineering", num: 25, stage: 4, status: "planned", title: "ML engineering", blurb: "Evaluate, track, and ship a model." },
];
