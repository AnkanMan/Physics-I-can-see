## Microtubules: growth, shrinkage, and hydrolysis

Model a microtubule as a one-dimensional filament of $n$ subunits, with length $L=nd$. The tip is on the right. Each subunit is either GTP-bound ($T$) or GDP-bound ($D$).

### 1. Growth and shrinkage without hydrolysis

A subunit is added at the tip with rate $u$ and removed with rate $\omega_T$. At $n=0$, only addition is allowed.

The length distribution satisfies
$$
\frac{\partial P(n,t)}{\partial t}
=uP(n-1,t)+\omega_TP(n+1,t)-(u+\omega_T)P(n,t),\qquad n\geq1,
$$
$$
\frac{\partial P(0,t)}{\partial t}=\omega_TP(1,t)-uP(0,t).
$$
For $u<\omega_T$, the stationary distribution is
$$
P_{\mathrm{ss}}(n)=\left(1-\frac{u}{\omega_T}\right)
\left(\frac{u}{\omega_T}\right)^n.
$$
For $u\geq\omega_T$, there is no normalizable stationary length distribution.

### 2. Add random hydrolysis

Each $T$ subunit, anywhere in the filament, independently converts to $D$ with rate $r$:
$$
T\xrightarrow{r}D.
$$
Every addition places a new $T$ at the tip. The tip state determines the addition and removal rates:

| Tip state | Addition rate | Removal rate |
|---|---|---|
| $T$ | $u$ | $\omega_T$ |
| $D$ | $u'$ | $\omega_D$ |
| Empty filament | $u$ | $0$ |

Here $d$ is the length per subunit; $u,u',\omega_T,\omega_D$ are tip-event rates, and $r$ is the hydrolysis rate per $T$ subunit. All rates have units of inverse time.

### 3. Kinetic Monte Carlo (Gillespie) update

If the filament contains $N_T$ hydrolysable subunits, the total event rate is
$$
R=\text{addition rate}+\text{removal rate}+rN_T.
$$

1. Choose addition, removal, or hydrolysis with probability equal to its rate divided by $R$.
2. Draw an independent uniform random number $q\in(0,1)$ and advance time by
   $$\Delta t=-\frac{\ln q}{R}.$$
3. Perform the chosen event. For hydrolysis, choose one of the $N_T$ subunits uniformly and change it to $D$.
4. Update the rates and repeat.

### Problem

1. Without hydrolysis, simulate the length and verify $P_{\mathrm{ss}}(n)$ for $u<\omega_T$. Estimate probabilities from the **time spent** at each length, rather than the number of event visits.
2. Include random hydrolysis using parameters from the reference below.
3. Plot $L(t)$ and a time–position kymograph showing the $T/D$ states. Identify periods of growth and rapid shrinkage.

Reference: J. S. Aparna, R. Padinhateeri and D. Das, [Scientific Reports **7**, 45747 (2017)](https://doi.org/10.1038/srep45747).
