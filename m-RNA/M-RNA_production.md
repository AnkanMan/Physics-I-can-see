## Noisy gene expression: mRNA production

Let $m$ be the number of mRNA molecules and $P(m,t)$ its probability distribution. The transcription rate is $k$, and each mRNA degrades independently with rate $\gamma$, so the total degradation rate is $\gamma m$.

### 1. Constitutive production

$$
\mathrm{DNA}\xrightarrow{k}\mathrm{mRNA},\qquad
\mathrm{mRNA}\xrightarrow{\gamma}\varnothing.
$$

Starting with no mRNA, $P(m,0)=\delta_{m,0}$, the master equation is
$$
\frac{\partial P(m,t)}{\partial t}
=kP(m-1,t)+\gamma(m+1)P(m+1,t)-(k+\gamma m)P(m,t),
$$
with $P(-1,t)=0$.

1. Using $G(z,t)=\sum_{m=0}^{\infty}z^mP(m,t)$, find $P(m,t)$ and its stationary limit $P_{\mathrm{ss}}(m)$.
2. Find the mean and variance of the mRNA copy number.
3. Verify the results with a Gillespie simulation using production rate $k$ and degradation rate $\gamma m$.

### 2. Regulated promoter

$$
\mathrm{OFF}\underset{k_{\mathrm{off}}}{\stackrel{k_{\mathrm{on}}}{\rightleftharpoons}}\mathrm{ON},
\qquad
\mathrm{ON}\xrightarrow{k}\mathrm{ON}+\mathrm{mRNA},
\qquad
\mathrm{mRNA}\xrightarrow{\gamma}\varnothing.
$$

Here $k_{\mathrm{on}}$ and $k_{\mathrm{off}}$ are the promoter activation and deactivation rates. Transcription occurs only in the ON state; degradation occurs in both states. Transcription leaves the promoter ON.

1. Simulate promoter switching, transcription, and degradation using Gillespie updates.
2. Plot $m(t)$ and estimate the stationary copy-number distribution, mean, and variance.
3. Compare the Fano factor $\operatorname{Var}(m)/\langle m\rangle$ with constitutive production at the same mean copy number. Examine how promoter switching changes the noise.

Reference: A. Raj et al., PLoS Biology **4**, e309 (2006).
