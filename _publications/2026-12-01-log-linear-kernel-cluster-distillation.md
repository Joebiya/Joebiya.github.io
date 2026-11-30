---
title: "Log-linear Kernel Cluster Distillation for Lightweight Neural Monte Carlo Denoising"
permalink: /publication/log-linear-kernel-cluster-distillation/
venue: "SIGGRAPH Asia 2026"
publication_status: accepted
header:
  teaser: log-linear-denoising.png
  teaser_alt: "Bistro street scene comparing the noisy input, our denoised result, the reference, and kernel archetypes."
authors: >-
  Ye Yuan, Zijuan Yuan, **Junyuan He**, Ziren Wang, Changyun Zhi,
  Chenxi Zhou, Boshan Liu, Yanwen Guo, Jie Guo
links:
  - label: ACM Digital Library
    label_zh: ACM 数字图书馆
    url: https://dl.acm.org/doi/10.1145/3829340.3842233
  - label: Project page and demo
    label_zh: 项目主页与演示
    url: https://yy6768.github.io/LLKCD/
description: "A lightweight neural Monte Carlo denoiser for real-time path tracing."
excerpt_separator: ""
---

We distill a larger model's filtering behavior into a lightweight Monte Carlo denoiser. The student predicts weights for representative kernels and residual offsets, then reconstructs the filters with a log-linear expansion. This keeps the prediction head compact and preserves image quality close to the teacher model.
