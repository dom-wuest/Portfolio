---
title: Automatic Shader Function Level of Detail using Neural Networks and Symbolic Regression
subtitle: "Master's thesis at KIT"
summary: "A data-driven approach to shader level of detail. Tiny MLPs and symbolic expressions are fitted automatically to approximate shader functions. The pipeline collects training data, fits the models, optimizes hyperparameters and evaluates candidates by rendering the shader end-to-end. It also explores fitting the models with respect to the final image using differentiable rendering."
date: 2026-03-01
cardimage: images/card.jpg
featureimage: images/card.jpg
# Hidden until there is something to show: the card is listed, but no page is
# built and the post stays out of the sitemap. Then either
#   - write the post below and remove _build (card shows "Read post"), or
#   - set externalURL: https://... for a standalone project page and keep _build,
#     like research/4_renderopt (card shows "Project page").
_build: # "build" in Hugo >= 0.123; CI pins 0.122
  render: never
  list: always
# The card shows a "Read post" button once this post has a body.
# Add the thesis PDF and source code here when they are published, e.g.
# links:
#   - github:
#       url: https://github.com/dom-wuest/...
#       label: Source code
#   - pdf:
#       url: /files/....pdf
#       label: Thesis
---
