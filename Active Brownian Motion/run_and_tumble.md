## Run and Tumble motion
Both ABP and RTP have same translational motion.
$$
\begin{aligned}
\dot{x}&=v_0\cos\theta,\\
\dot{y}&=v_0\sin\theta.
\end{aligned}
$$
They distinguish themselves in how the the rotation happen. The orientation remains constant between successive tumbling events:
$$
\boxed{
\frac{d\theta}{dt}
=\sum_k\Delta\theta_k\,\delta(t-t_k)
}
$$
where:
- $t_k$ are events of a Poisson process with rate $\alpha$.
- $\Delta\theta_k$ are independent, uniformly distributed angular increments in $(-\pi,\pi)$.
Thus,
$$
\theta(t)=\theta(0)+\sum_{t_k\leq t}\Delta\theta_k
\quad (\mathrm{mod}\ 2\pi).
$$
The trajectory consists of straight segments connected by sudden changes in direction. This simmulation required Gillespie waiting time method. 