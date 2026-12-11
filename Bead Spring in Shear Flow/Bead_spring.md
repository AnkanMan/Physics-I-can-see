## Bead spring in Shear flow

The continuous Langevin equations are
$$
\frac{dy}{dt}=-\frac{k}{\Gamma}y+\sqrt{2D}\,\xi(t),
\qquad
\frac{dx}{dt}=-\frac{k}{\Gamma}x+\dot{\gamma}y.
$$
Here $\xi(t)$ is Gaussian white noise with $\langle\xi(t)\rangle=0$ and $\langle\xi(t)\xi(t')\rangle=\delta(t-t')$.

The discretized equations are given by,
$$
\Delta y = -\frac{k}{\Gamma} y \Delta t + \sqrt{2D\Delta t} \, \xi,\\
\Delta x = -\frac{k}{\Gamma} x\Delta t + \dot{\gamma} y \Delta t.
$$
Here, $x,y$ are the bead coordinates, $k$ is the spring constant, $\Gamma$ is the drag coefficient, $\dot{\gamma}$ is the shear rate, $D$ is the diffusion coefficient along $y$, $\Delta t$ is the time step, and $\xi$ is an independent Gaussian random number with mean zero and variance one at each step.

### Problem

The steady-state distribution is
$$
P_{\mathrm{ss}}(x,y)=\frac{1}{\pi D\dot{\gamma}(\Gamma^2/k^2)}
\exp\left[-\frac{2k^3}{D\dot{\gamma}^2\Gamma^3}
\left(x^2-\frac{\dot{\gamma}\Gamma}{k}xy+\frac{\dot{\gamma}^2\Gamma^2}{2k^2}y^2\right)\right].
$$

1. Using $x=r\cos\phi$ and $y=r\sin\phi$, find $P_{\mathrm{ss}}(r,\phi)$, the angular distribution $R_{\mathrm{ss}}(\phi)$, and the angle $\phi_m$ at which it is maximum.
2. Check the results with a Langevin simulation using the updates above.
