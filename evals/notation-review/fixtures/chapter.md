# Regression and a randomized experiment

We observe $N$ units in an experiment. For unit $i$ the outcome is $Y_i$ and the covariates are $\mathbf{x}_i$.

The least squares estimator is
$$
\hat\beta = (X'X)^{-1} X'Y,
$$
and its variance given the covariates is $\text{Var}(\hat\beta | X) = \sigma^2 (X'X)^{-1}$.

The number of treated units is $N_1 = \sum_{i=1}^{N} I(W_i = 1)$, and the average treatment effect is
$\tau = \mathbb{E}[Y_i(1) - Y_i(0)]$.

For the Bayesian model we draw posterior predictive replicates $\tilde{y} \sim p(\tilde{y} | y)$.
