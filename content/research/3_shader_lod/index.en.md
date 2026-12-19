---
title: Automatic Shader Function Level of Detail using Neural Networks and Symbolic Regression
subtitle: "Master's thesis at KIT"
summary: "A data-driven approach to shader level of detail. Tiny MLPs and symbolic expressions are fitted automatically to approximate shader functions. The pipeline collects training data, fits the models, optimizes hyperparameters and evaluates candidates by rendering the shader end-to-end. It also explores fitting the models with respect to the final image using differentiable rendering."
date: 2026-07-30
cardimage: images/card.jpg
cardvideo: images/card.mp4
featureimage: images/card.jpg
caption: 'The original shader next to three levels of detail, with render time and image error (FLIP). Shader: ["Jewel Spheres in a Golden Room"](https://www.shadertoy.com/view/7fBSWy) by Onicron, adapted, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).'
links:
  - github:
      url: https://github.com/dom-wuest/ShaderLOD
      label: Source code
  - pdf:
      url: /files/Automatic_Shader_Function_Level_of_Detail.pdf
      label: Thesis
---

## Motivation
Procedural fragment shaders are often expensive to evaluate, because they run at full cost for every pixel they cover. For meshes and textures, level of detail (LOD) is the standard answer: use a cheaper version wherever full detail is not needed. Shader LOD applies the same idea to code and derives progressively cheaper versions of a shader while keeping the output perceptually close to the original.

Previous work transforms the shader code itself, for example with rewrite rules. My thesis takes a data-driven approach at the granularity of **functions**: pick a function in the shader, record its inputs and outputs while rendering, fit a cheap approximation to this data and put it in place of the original. The pipeline does not need to know what the function computes.

## Pipeline
After collecting the training data, the pipeline runs in a loop. It proposes a candidate, fits it to the data and evaluates it inside the rendered shader. The measured render time and image error then guide the choice of the next candidates.

{{< figSingle src="images/pipeline_overview-light.png" srcDark="images/pipeline_overview-dark.png" alt="Pipeline: collect training data, propose a candidate, fit it, evaluate performance and correctness" caption="The optimization pipeline. For symbolic regression, the search is guided by the error on the training data instead of the rendered result." >}}

The main contributions are:
- **An automated pipeline** that parses a shader, collects data for a target function with arbitrary signature, fits candidates and evaluates each one in the rendered shader.
- **A comparison of three function approximators**: lookup tables (LUT), symbolic regression (SR) using PySR, and small neural networks (MLP), which are evaluated directly in the fragment shader using cooperative vectors.
- **An architecture search per target** with Bayesian optimization, comparing single- and multi-objective formulations of render time and image error.
- **A comparison of function-space and image-space training**, the latter by differentiating through the shader with Slang.

## Levels of detail
There is no single best approximation, only different trade-offs between render time and image error. The Pareto-optimal candidates, for which no other candidate is both faster and more accurate, form the levels of detail. In the example below, each level replaces the same function with a small neural network. Further to the right, the approximation is coarser and the image error grows.

{{< figSingle src="images/lod_levels-light.png" srcDark="images/lod_levels-dark.png" alt="Renders and FLIP error maps of four levels of detail with their render times, above the reference render and plots of FLIP error and render time per Pareto index" caption=`Levels of detail along the Pareto front: renders (top), FLIP error maps (middle), and the reference with error and render time per Pareto index (bottom). Render times were measured on an RTX 3060. LOD 0 was re-rendered on an RTX 3070 with the same network weights, because the original render contained artifacts that I attribute to a driver bug. Its image, error map and FLIP value (0.0522, in the thesis 0.0605) come from the re-render. Shader: ["Jewel Spheres in a Golden Room"](https://www.shadertoy.com/view/7fBSWy) by Onicron, function "sceneProbe", adapted, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).` >}}

## Results

### Three approximators on one target
The target function in this example ray marches the height field of an ocean. All three approximators get faster than the reference, and the MLP reaches the lowest error.

{{< figSingle src="images/approximator_comparison-light.png" srcDark="images/approximator_comparison-dark.png" alt="Renders, FLIP error insets and Pareto fronts of MLP, symbolic regression and lookup table approximations" caption=`MLP, symbolic regression and lookup table on the same target, measured on an RTX 3060 at 1280×720. Shader: ["Buoy"](https://www.shadertoy.com/view/XdsGDB) by TekF, function "traceOcean", adapted, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (source header: [3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/)).` >}}

### Each approximator has its own domain
I evaluated the method on seven shaders from [Shadertoy](https://www.shadertoy.com), with target functions ranging from 3 to 10 input dimensions:

Approximator | Works well | Limitation
-------------|------------|-----------
Lookup table | Low-dimensional targets, very low error given enough memory | Degrades sharply beyond four input dimensions
Symbolic regression | Cheapest candidates, no host-side changes | Candidates collapse into a narrow band of render times, so it is a poor LOD generator
MLP | Spans a wide range of speedup and error, scales to high-dimensional inputs | Most expensive to evaluate, only pays off for costly targets

### Image-space training helps some shaders and hurts others
A low error on the training data does not always translate to a low error in the rendered image. As an alternative, the MLP can be trained directly on the rendered image by differentiating through the shader. This lowers the error where the target is evaluated once per pixel (top). It becomes unstable where the target is evaluated many times per pixel, such as a ray-marched signed distance function (bottom). These experiments cover two shaders and a single training view, so they are exploratory.

{{< figSingle src="images/view_driven_comparison-light.png" srcDark="images/view_driven_comparison-dark.png" alt="Function-space and image-space training compared on two shaders" caption=`Function-space and image-space training compared. Top: ["Spherical Harmonics lighting"](https://www.shadertoy.com/view/lt2GRD) by jimmikaelkael, adapted, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Bottom: ["Raymarching - Primitives"](https://www.shadertoy.com/view/Xds3zN) by Inigo Quilez, adapted, MIT, Copyright © 2013 Inigo Quilez.` >}}

## Limitations and Future Work
- **Selecting the target function is still manual.** A heuristic finds promising functions, but it produces false positives and false negatives.
- **Only compute-bound shaders were tested.** Shadertoys are dominated by arithmetic. The results should not be extrapolated to workloads limited by memory, such as path tracing.
- **Function boundaries are not always the best place to cut.** Many functions take more inputs than they need. In one experiment, choosing fewer inputs by hand reduced the error at a comparable render time.

For details about the method and the full evaluation, take a look at the [thesis](/files/Automatic_Shader_Function_Level_of_Detail.pdf).

## Acknowledgments
Special thanks to my supervisors Mikhail Dereviannykh and Dr. Johannes Schudeiske for their guidance and support. I would also like to thank the authors of the Shadertoys used in this work for sharing them publicly.
