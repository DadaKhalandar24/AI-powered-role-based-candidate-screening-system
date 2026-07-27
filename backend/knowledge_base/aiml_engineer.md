# AI/ML Engineering Knowledge Base

## Neural Networks and Deep Learning Architecture
Deep Learning models rely on stacked layers of artificial neurons to learn representations of data. Standard architectures include Multilayer Perceptrons (MLPs), Convolutional Neural Networks (CNNs) for spatial data, Recurrent Neural Networks (RNNs/LSTMs) for sequential data, and Transformer architectures based on self-attention mechanisms.

### Activation Functions
Activation functions introduce non-linearity into neural networks, allowing them to learn complex patterns.
- **ReLU (Rectified Linear Unit)**: $f(x) = \max(0, x)$. Fast to compute, mitigates vanishing gradients for positive inputs, but suffers from the "Dying ReLU" problem where neurons get permanently deactivated if weights update such that output is always negative.
- **Leaky ReLU / ELU**: Variants designed to address Dying ReLU by allowing a small, non-zero gradient for negative inputs ($f(x) = \max(\alpha x, x)$).
- **Sigmoid & Tanh**: Used primarily in binary classification output layers or gate mechanisms (LSTMs). Sigmoid maps outputs to $(0, 1)$, Tanh to $(-1, 1)$. Both suffer from vanishing gradients when inputs are extreme ($|x| \gg 0$).
- **GELU (Gaussian Error Linear Unit)**: $f(x) = x \cdot \Phi(x)$, heavily used in modern Transformer models like BERT and GPT for smoother gradient dynamics.

### Backpropagation and Optimization
Backpropagation calculates the gradient of the loss function with respect to each weight using the chain rule. Optimizers use these gradients to update parameters:
- **SGD (Stochastic Gradient Descent)**: Updates parameters using individual samples or mini-batches. Can be noisy and get stuck in local minima or saddle points.
- **Momentum**: Accelerates SGD in the relevant direction and dampens oscillations by incorporating past gradients ($v_t = \beta v_{t-1} + (1-\beta) \nabla L$).
- **Adam (Adaptive Moment Estimation)**: Combines Momentum (first moment of gradients) and RMSProp (second moment of gradients). Maintains exponentially decaying average of past gradients and squared gradients. AdamW adds decoupled weight decay to fix L2 regularization issues in Adam.

---

## Transformers & Attention Mechanisms
Transformers replaced recurrent networks by processing entire sequences in parallel using self-attention.

### Scaled Dot-Product Attention
Attention is computed as:
$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$
Where $Q$ (Query), $K$ (Key), and $V$ (Value) are linear projections of the input embeddings. The scale factor $\sqrt{d_k}$ prevents dot products from growing excessively large in high dimensions, which would push softmax into regions with extremely small gradients.

### Multi-Head Attention
Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions. Inputs are projected into $h$ different Query, Key, and Value spaces, attention is computed independently for each head, concatenated, and linearly transformed back.

### Positional Encoding
Since self-attention contains no inherent sense of sequence order, positional encodings (sinusoidal functions or learned positional embeddings) are added to the input embeddings to inject positional information. RoPE (Rotary Position Embedding) is widely used in modern LLMs to encode relative positions via complex rotation matrix operations.

---

## Retrieval-Augmented Generation (RAG) Architecture

### Vector Databases and Embeddings
RAG systems augment Large Language Model (LLM) prompts with retrieved domain-specific knowledge:
1. **Embedding Generation**: Text chunks are converted into dense vector representations using embedding models (e.g., `all-MiniLM-L6-v2`, `text-embedding-3-small`). Embeddings map semantic meaning into a continuous vector space.
2. **Indexing & Vector Search**: Chunks and vectors are indexed in vector databases (e.g., ChromaDB, FAISS, Pinecone, Qdrant). Retrieval uses similarity metrics such as Cosine Similarity, Dot Product, or Euclidean Distance ($L_2$).
3. **Hierarchical & Hybrid Search**: Combines dense vector similarity with sparse keyword retrieval (BM25) using Reciprocal Rank Fusion (RRF) to balance keyword precision with semantic recall.

### Chunking Strategies
- **Fixed-size Chunking**: Splits text by token/character length with overlapping buffers (e.g., 500 tokens with 50-token overlap). Simple but may split coherent ideas across boundaries.
- **Semantic Chunking**: Breaks text at logical boundaries (paragraphs, headings, or semantic shifts detected by embedding distance between consecutive sentences).

### Advanced RAG Techniques
- **Query Rewriting / Expansion**: Expands user queries into multiple variations or decomposes complex sub-queries to maximize retrieval recall.
- **Reranking**: Uses cross-encoder models (e.g., BGE-Reranker, Cohere Rerank) to re-score top-K retrieved chunks before passing them to the generator LLM.
- **Self-Correction & Hypothetical Document Embeddings (HyDE)**: Generates a candidate answer first, embeds the answer, and retrieves matching reference chunks.

---

## Machine Learning Systems & MLOps

### Model Overfitting & Generalization
- **Regularization**: $L_1$ (Lasso) promotes sparsity by adding absolute weight penalties. $L_2$ (Ridge) penalizes large weights proportionally to their square.
- **Dropout**: Randomly zeroes out a fraction of activations during training to prevent co-adaptation of features.
- **Early Stopping**: Halts training when validation loss stops improving over a predefined patience threshold.

### Model Evaluation Metrics
- **Classification**: Precision (Exactness), Recall (Completeness), F1-Score (Harmonic mean of Precision & Recall), ROC-AUC (Tradeoff between True Positive Rate and False Positive Rate across classification thresholds).
- **Regression**: Mean Squared Error (MSE), Root Mean Squared Error (RMSE), Mean Absolute Error (MAE), R-squared ($R^2$).
- **LLM Evaluation**: BLEU, ROUGE, BERTScore, and LLM-as-a-Judge frameworks evaluating Faithfulness, Answer Relevance, and Context Precision.

### Model Deployment and Monitoring
- **Quantization**: Reduces precision of weights (e.g., FP32 to INT8/INT4) using Post-Training Quantization (PTQ) or Quantization-Aware Training (QAT) to cut memory usage and inference latency.
- **Data & Concept Drift**: Data drift occurs when input feature distributions shift over time ($P(X)$ changes). Concept drift occurs when the target mapping shifts ($P(Y|X)$ changes). Monitored using Kolmogorov-Smirnov tests or Population Stability Index (PSI).
