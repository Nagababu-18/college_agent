# Data Mining - Unit 3: Association Rules (sample notes)

## 1. What are association rules?
Association rule mining finds items that often occur together in a dataset of transactions.
Example: in a supermarket, customers who buy bread often also buy butter. Rule: {bread} -> {butter}.

## 2. Support
Support of an itemset = (number of transactions containing the itemset) / (total transactions).
Example: if 3 out of 10 bills contain both bread and butter, support = 30%.

## 3. Confidence
Confidence of A -> B = support(A and B) / support(A).
It tells how often the rule is true when A is present.
Example: bread is in 5 bills and bread+butter in 3 bills, so confidence = 3/5 = 60%.

## 4. Lift
Lift = confidence(A -> B) / support(B). Lift > 1 means A and B occur together more than by chance.

## 5. Apriori algorithm
Idea: every subset of a frequent itemset must also be frequent (Apriori property).
Steps:
1. Find all frequent 1-itemsets (support >= minimum support).
2. Join frequent k-itemsets to make candidate (k+1)-itemsets.
3. Prune candidates that have an infrequent subset.
4. Count support of candidates and keep the frequent ones.
5. Repeat until no new frequent itemsets; then generate rules with confidence >= minimum confidence.

## 6. FP-Growth
FP-Growth builds a compact FP-tree and mines frequent itemsets without generating candidates, so it is faster than Apriori on large data.
