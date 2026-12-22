// The curriculum. status: "ready" (built), "done" (passed check), "planned" (not built yet).
// Claude updates `status` as modules are built and completed.

export const STAGES = [
  { id: 1, title: "Foundations", blurb: "The few ideas everything else is built on." },
  { id: 2, title: "Classical ML", blurb: "Simple, dependable models that are still used everywhere." },
  { id: 3, title: "Deep learning", blurb: "Networks of tiny parts that learn to see and read." },
  { id: 4, title: "Modern & advanced", blurb: "Chatbots, image makers and other modern AI." },
];

export const MODULES = [
  { id: "01-what-is-learning", num: 1, stage: 1, status: "ready", title: "What is learning?", blurb: "How a computer finds a pattern in examples. Start here." },
  { id: "02-vectors-matrices", num: 2, stage: 1, status: "planned", title: "Vectors & matrices", blurb: "How computers turn pictures, words and people into lists of numbers." },
  { id: "03-calculus-gradients", num: 3, stage: 1, status: "planned", title: "Calculus & gradients", blurb: "How to tell which way is downhill, and why that is the key to training." },
  { id: "04-probability", num: 4, stage: 1, status: "planned", title: "Probability & statistics", blurb: "How to make good guesses when you can't be certain." },
  { id: "05-optimization", num: 5, stage: 1, status: "planned", title: "Optimization", blurb: "Faster and smarter ways to walk downhill." },

  { id: "06-linear-regression", num: 6, stage: 2, status: "planned", title: "Linear regression", blurb: "Use many clues at once to predict a number." },
  { id: "07-logistic-regression", num: 7, stage: 2, status: "planned", title: "Logistic regression", blurb: "Predict yes or no, like spam or not spam." },
  { id: "08-generalization", num: 8, stage: 2, status: "planned", title: "Generalization", blurb: "Why a model can ace its practice questions and fail the real exam." },
  { id: "09-trees-ensembles", num: 9, stage: 2, status: "planned", title: "Trees & ensembles", blurb: "Models that ask a series of yes/no questions." },
  { id: "10-knn-svm-kernels", num: 10, stage: 2, status: "planned", title: "kNN, SVM, kernels", blurb: "Judge something new by what it's most similar to." },
  { id: "11-unsupervised", num: 11, stage: 2, status: "planned", title: "Unsupervised learning", blurb: "Find groups in data when nobody gives you the answers." },

  { id: "12-neurons-mlps", num: 12, stage: 3, status: "planned", title: "Neurons & MLPs", blurb: "What a “neuron” in AI really is, and what happens when you stack them." },
  { id: "13-backprop", num: 13, stage: 3, status: "planned", title: "Backprop from scratch", blurb: "How a network works out which of its knobs caused a mistake." },
  { id: "14-training-deep-nets", num: 14, stage: 3, status: "planned", title: "Training deep nets", blurb: "Why training goes wrong, and how to read the warning signs." },
  { id: "15-pytorch", num: 15, stage: 3, status: "planned", title: "PyTorch for real", blurb: "The tool most AI is built with, and how to review code that uses it." },
  { id: "16-cnns", num: 16, stage: 3, status: "planned", title: "CNNs", blurb: "How computers learn to see." },
  { id: "17-sequences-embeddings", num: 17, stage: 3, status: "planned", title: "Sequences & embeddings", blurb: "How words become numbers that carry meaning." },

  { id: "18-transformers", num: 18, stage: 4, status: "planned", title: "Attention & Transformers", blurb: "The idea behind ChatGPT and Claude. Train a tiny one on your own GPU." },
  { id: "19-llms", num: 19, stage: 4, status: "planned", title: "LLMs: tokens to sampling", blurb: "How a chatbot picks its next word." },
  { id: "20-fine-tuning", num: 20, stage: 4, status: "planned", title: "Fine-tuning & LoRA", blurb: "Teach an existing model something new, cheaply." },
  { id: "21-generative", num: 21, stage: 4, status: "planned", title: "Generative models", blurb: "How AI creates images from noise." },
  { id: "22-contrastive-retrieval", num: 22, stage: 4, status: "planned", title: "Contrastive & retrieval", blurb: "Search by meaning instead of exact words." },
  { id: "23-reinforcement-learning", num: 23, stage: 4, status: "planned", title: "Reinforcement learning", blurb: "Learning by trial, error and reward." },
  { id: "24-interpretability", num: 24, stage: 4, status: "planned", title: "Interpretability", blurb: "Look inside a model to see what it has learned." },
  { id: "25-ml-engineering", num: 25, stage: 4, status: "planned", title: "ML engineering", blurb: "Test it, ship it, and keep it working, with AI agents doing the typing." },
];
