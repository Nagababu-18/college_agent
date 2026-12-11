# Machine Learning - Unit 2: Supervised Learning (sample notes)

## Linear regression
Predicts a number: y = w0 + w1*x. Trained by minimising mean squared error (gradient descent or normal equation).

## Logistic regression
Predicts a class probability with the sigmoid function; decision boundary at 0.5. Loss: cross-entropy.

## Decision trees
Split on the feature with the highest information gain (entropy) or lowest Gini index. Prone to overfitting; control with max depth or pruning.

## k-Nearest Neighbours
Classify by majority vote of the k closest training points (Euclidean distance). Choose k with cross-validation.

## Evaluation
Accuracy, precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = harmonic mean of precision and recall, confusion matrix.

## Bias-variance trade-off
Simple models underfit (high bias); complex models overfit (high variance). Use regularisation and cross-validation.
