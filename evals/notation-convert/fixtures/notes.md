# Notes on a completely randomized experiment

Following Imbens and Rubin (2015, ch. 6), take a finite population of $N$ units, of which $N_t$ are
treated and $N_c = N - N_t$ are controls. The finite-sample average treatment effect is
$$
\tau_{fs} = \frac{1}{N} \sum_{i=1}^{N} \left( Y_i(1) - Y_i(0) \right),
$$
estimated by $\hat\tau = \bar{Y}_t^{obs} - \bar{Y}_c^{obs}$, with the Neyman variance estimate
$\hat{V} = s_t^2 / N_t + s_c^2 / N_c$.

For a Bayesian analysis of the outcomes, following Gelman et al., let $y_i \sim N(\mu, \sigma^2)$, so that
$\sigma^2$ is the variance, and draw posterior predictive replicates $\tilde{y} \sim p(\tilde{y} | y)$.
