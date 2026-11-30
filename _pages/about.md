---
permalink: /
title: "About Me"
author_profile: true
redirect_from:
  - /about/
  - /about.html
  - /cv/
  - /resume
  - /resume/
---

I'm Joebiya, a master's student at Nanjing University's School of Computer Science. I completed my undergraduate studies at Kuang Yaming Honors School in June 2026.

My research interests include real-time rendering, Monte Carlo denoising, super-resolution, and frame interpolation.

From November 2025 to April 2026, I worked as a game engine development intern at Tencent, where I helped optimize mobile wind-field simulation and evaluated neural texture compression.

{% assign featured_publications = site.publications | where: "featured", true %}
{% if featured_publications.size > 0 %}
## Selected Publications

{% for post in featured_publications reversed %}
{% include archive-single.html heading_level=3 %}
{% endfor %}
{% endif %}
