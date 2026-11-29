<h1 align="center">Hi, I'm Chen (KedoKudo)</h1>
<p align="center">Computational Scientist at Oak Ridge National Laboratory · Neutron Scattering · AI Research · Scientific Software</p>

I work at the intersection of **neutron scattering science**, **AI research**, and **scientific software engineering**: building the software that turns raw neutron events into physics, and exploring how AI can accelerate the way we do science.

## What I Do

- **Neutron scattering**: data reduction and analysis software for neutron imaging and diffraction instruments at ORNL
- **AI research**: applying foundation models and agentic systems to scientific workflows, from data reduction to automated analysis
- **Software engineering**: a correct, fast Rust core for the science, with thin Python, GUI or command-line front ends for whoever needs them

## Currently Exploring

<!-- AI-HIGHLIGHT:START -->
- Deep in [NEREIDS](https://github.com/ornlneutronimaging/NEREIDS), where I recently validated our forward model against SAMMY for cases with gaps in the Ta oracle and chased down a low-energy lattice ripple fix.
- Actively developing [rustpix](https://github.com/ornlneutronimaging/rustpix), tackling TPX3 timing decisions, TDC setting deprecations, and SNS gap-neutron documentation.
- Maintaining the distribution side of things through [homebrew-rustpix](https://github.com/ornlneutronimaging/homebrew-rustpix) to make installation smoother.
- Contributing upstream to [Mantid](https://github.com/mantidproject/mantid) with code and reviews on the neutron data reduction framework.
<!-- AI-HIGHLIGHT:END -->

<sub>Written by <a href="https://www.anthropic.com/claude">Claude</a> from my recent public GitHub activity, updated November 23, 2026. See <a href="scripts/ai_highlight.py">how</a>.</sub>

## Featured Projects

**Neutron scattering**

- [rustpix](https://github.com/ornlneutronimaging/rustpix): Rust library for Timepix3 pixel detector data, with clustering, centroiding and Python bindings.
- [Mantid](https://github.com/mantidproject/mantid): Collaborative neutron and muon scattering analysis suite with global contributors.
- [iMars3D](https://github.com/ornlneutronimaging/iMars3D): Neutron imaging reconstruction workflow powering instrument operations at ORNL.
- [mcpevent2hist](https://github.com/ornlneutronimaging/mcpevent2hist): Transforms raw MCP detector events into analysis-ready histograms.
- [iBeatles](https://github.com/ornlneutronimaging/iBeatles): Utility collection that streamlines neutron imaging beamline experiments.

**AI for science**

- [PLEIADES](https://github.com/lanl/PLEIADES): LANL/ORNL research on scalable, AI-enhanced experimental workflows.
- [NEREIDS](https://github.com/ornlneutronimaging/NEREIDS): MCP-enabled neutron imaging analysis with new resolution models for AI-assisted workflows.

[LinkedIn](https://www.linkedin.com/in/chen-z-5a081725/) · [Google Scholar](https://scholar.google.com/citations?user=aPdsom8AAAAJ&hl=en) · [ORNL](https://www.ornl.gov/staff-profile/chen-zhang) · [ORCID](https://orcid.org/0000-0001-8374-4467)

<details>
<summary><b>Toolbox</b></summary>

<br>

Python · Rust · C++ · CMake · Jupyter · Docker · Linux · macOS

Claude Code · OpenRouter · uv · GitHub Actions

</details>

<details>
<summary><b>GitHub stats</b></summary>

<br>

<p align="center">
  <img src="assets/stats.svg" alt="GitHub snapshot: 70 stars, 42 followers, 137 repositories. Top languages: Python (52.1%), Rust (31.3%), C++ (8.6%), Vim Script (3.3%), JavaScript (2%), CSS (0.5%)." />
</p>

<p align="center"><sub>Synced Sunday, November 29, 2026 at 10:34 AM CST</sub></p>

</details>

<details>
<summary><b>How this profile works</b></summary>

<br>

This README is not edited by hand. It is the output of a small agentic pipeline in this repo:

1. A scheduled GitHub Action runs [`scripts/update_profile.py`](scripts/update_profile.py) with [`uv`](https://docs.astral.sh/uv/) (zero-setup Python with [PEP 723](https://peps.python.org/pep-0723/) inline dependencies) to pull live stats from the GitHub API and render this page from a template.
2. Each week, [`scripts/ai_highlight.py`](scripts/ai_highlight.py) sends my recent public activity to Claude through [OpenRouter](https://openrouter.ai) (one environment variable swaps the model), which writes the *Currently Exploring* section.
3. The pipeline was built and is maintained with [Claude Code](https://claude.com/claude-code), the same agentic tooling I use day to day for scientific software.

</details>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KedoKudo/KedoKudo/output/github-snake-dark.svg" />
    <img alt="Snake animation eating my GitHub contribution graph" src="https://raw.githubusercontent.com/KedoKudo/KedoKudo/output/github-snake.svg" />
  </picture>
</p>
