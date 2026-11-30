---
title: "面向轻量级神经蒙特卡洛降噪的对数线性核聚类蒸馏"
permalink: /zh/publication/log-linear-kernel-cluster-distillation/
translation_of: /publication/log-linear-kernel-cluster-distillation/
description: "面向实时路径追踪的轻量级神经蒙特卡洛降噪器。"
teaser_alt: "Bistro 街景对比图，展示含噪输入、我们方法的降噪结果、参考图像和代表性滤波核。"
share: true
---

{% assign publication = site.publications | where: "url", page.translation_of | first %}
<p lang="en">{{ publication.title | escape }}</p>
{% include publication-details.html publication=publication %}

我们将较大模型的滤波行为蒸馏到一个轻量级蒙特卡洛降噪器中。学生模型预测代表性滤波核的权重和残差偏移，再通过对数线性展开重建滤波器。这样既缩小了预测头，也使降噪后的图像质量接近教师模型。
