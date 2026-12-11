## Active Brownian

The continuous Langevin equations are
$$
\frac{dx}{dt}=v_0\cos\phi(t),\qquad
\frac{dy}{dt}=v_0\sin\phi(t),\qquad
\frac{d\phi}{dt}=\sqrt{2D_R}\,\eta(t).
$$
Here $v_0$ is the propulsion speed, $D_R$ is the rotational diffusion coefficient, and $\eta(t)$ is Gaussian white noise with $\langle\eta(t)\rangle=0$ and $\langle\eta(t)\eta(t')\rangle=\delta(t-t')$. The persistence time is $\tau=1/D_R$.

The discretized equations are
$$
\Delta x=v_0\cos\phi\,\Delta t,\qquad
\Delta y=v_0\sin\phi\,\Delta t,\qquad
\Delta\phi=\sqrt{2D_R\Delta t}\,\xi,
$$
where $\Delta t$ is the time step and $\xi$ is an independent Gaussian random number with mean zero and variance one at each step. All increments use the angle at the start of the step.

### Problem

Starting from $x(0)=y(0)=0$ with a fixed initial angle $\phi(0)$:

1. Find $\langle x(t)\rangle$, $\langle x^2(t)\rangle$, $\langle y^2(t)\rangle$, and the short-time behaviour of $\sigma_x^2$ and $\sigma_y^2$.
2. Check the results with a Langevin simulation.

Reference: U. Basu, S. N. Majumdar, A. Rosso and G. Schehr, [Phys. Rev. E **98**, 062121 (2018)](https://doi.org/10.1103/PhysRevE.98.062121), Appendix C.
