# Data Science Knowledge Base

## Exploratory Data Analysis & Feature Engineering

### Missing Data Imputation
- **Mean/Median Imputation**: Replaces missing values with feature statistics. Fast but distorts variance and correlation structures.
- **KNN Imputation**: Uses $K$-nearest neighbors based on non-missing features to estimate missing values. Preserves relationships better but computationally expensive ($O(N^2)$).
- **MICE (Multivariate Imputation by Chained Equations)**: Models each feature with missing values as a function of other features iteratively.

### Feature Scaling & Transformation
- **Standardization ($Z$-Score)**: $x' = \frac{x - \mu}{\sigma}$. Scales features to zero mean and unit variance. Necessary for distance-based algorithms (KNN, SVM, K-Means) and gradient descent optimization.
- **Min-Max Scaling**: $x' = \frac{x - x_{\min}}{x_{\max} - x_{\min}}$. Maps data to range $[0, 1]$. Sensitive to outliers.
- **Log Transformation / Box-Cox**: Reduces skewness in positive right-skewed feature distributions to satisfy normality assumptions of linear models.

### Categorical Encoding
- **One-Hot Encoding**: Converts categorical variables into $N$ binary dummy columns. Increases dimensionality; subject to dummy variable trap if baseline column isn't dropped.
- **Target Encoding**: Replaces categories with the mean target value for each group. Prone to data leakage and overfitting; mitigated with cross-validation smoothing and noise injection.

---

## Statistical Modeling & Hypothesis Testing

### Hypothesis Testing Concepts
- **Null ($H_0$) and Alternative ($H_1$) Hypotheses**: $H_0$ states no effect or difference exists; $H_1$ posits a significant effect.
- **$p$-value**: The probability of observing results at least as extreme as the sample under $H_0$. If $p < \alpha$ (typically 0.05), reject $H_0$.
- **Type I & Type II Errors**:
  - **Type I Error ($\alpha$)**: False Positive (rejecting true $H_0$).
  - **Type II Error ($\beta$)**: False Negative (failing to reject false $H_0$).
  - **Statistical Power ($1 - \beta$)**: The probability of correctly rejecting a false null hypothesis.

### A/B Testing Methodology
- **Sample Size Calculation**: Determined by baseline conversion rate, Minimum Detectable Effect (MDE), statistical significance ($\alpha$), and power ($1-\beta$).
- **Novelty Effect & Primacy Effect**: Users may react positively to new UI changes temporarily (novelty) or resist change initially (primacy). Mitigated by running tests for full business cycles (minimum 1-2 weeks).

---

## Supervised & Unsupervised Machine Learning

### Ensemble Methods
- **Bagging (Bootstrap Aggregating - Random Forest)**: Trains multiple independent models on bootstrapped subsets of training data and averages outputs (or majority votes). Reduces variance without increasing bias.
- **Boosting (XGBoost, LightGBM, CatBoost)**: Trains sequential weak learners (shallow decision trees) where each tree focuses on errors/residuals of previous models. Reduces bias and variance, but susceptible to overfitting if hyperparameter tuning is neglected.

### Unsupervised Learning & Clustering
- **K-Means Clustering**: Partitioning algorithm minimizing intra-cluster Inertia (Sum of Squared Errors to cluster centroids). Sensitive to initial centroid placement (mitigated by K-Means++) and requires specifying $K$ upfront (determined via Elbow Method or Silhouette Analysis).
- **DBSCAN (Density-Based Spatial Clustering)**: Clusters high-density areas separated by low-density regions. Discovers arbitrary-shaped clusters and automatically flags outliers as noise.
- **PCA (Principal Component Analysis)**: Dimensionality reduction technique finding orthogonal axes (eigenvectors of data covariance matrix) that maximize variance explained.

---

## Model Diagnostics & Validation

### Cross-Validation Strategies
- **$K$-Fold Cross Validation**: Data divided into $K$ equal folds; model trained on $K-1$ and validated on remaining fold iteratively.
- **Stratified $K$-Fold**: Preserves target class distribution ratio across folds; crucial for imbalanced datasets.
- **Time Series Split**: Forward-chaining evaluation to prevent temporal data leakage (never validate on past data using future data).

### Imbalanced Classification Techniques
- **Resampling**: SMOTE (Synthetic Minority Over-sampling Technique) generates synthetic minority samples along feature-space line segments. Undersampling drops majority samples.
- **Cost-Sensitive Learning**: Adjusts loss function class weights (e.g., `class_weight='balanced'`) to penalize minority misclassifications more severely.
