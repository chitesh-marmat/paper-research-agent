"""
All prompt templates in one place.
Each function returns the user-turn message to send to Claude.
The paper text is always passed as a cached system block by the calling agent.
"""


def summary_prompt(field: str = "machine learning") -> str:
    return f"""\
You are analyzing a {field} research paper. Produce a structured summary with exactly these three sections:

## Plain Language Summary
One paragraph (4-6 sentences) written for a graduate student who is smart but unfamiliar with this specific paper. Explain what problem the paper solves, how it solves it, and why that matters. No jargon without explanation.

## Technical Summary
One dense paragraph preserving the precise technical language of the paper. Include the core mathematical or algorithmic idea, the key result, and the evaluation setting.

## Key Contributions
A bullet list of 4-7 concrete contributions the paper makes. Be specific — don't write "proposes a new method", write what the method actually does.

Keep the total response under 600 words. Ground every claim in the paper text."""


def equations_prompt() -> str:
    return """\
Extract every significant equation, formula, or mathematical expression from the paper. For each one:

1. **Equation** — write it out exactly as it appears (in LaTeX if available, plain text otherwise)
2. **What it defines** — in one sentence, what mathematical object or relationship this equation expresses
3. **Variables** — define every symbol used: what it represents, its domain/type/units where applicable
4. **Role in the paper** — where this equation is used and what it enables (e.g., "this is the core estimator in Section 3", "this defines the optimisation objective the method minimises")
5. **Intuition** — one sentence of plain-language intuition that does not assume familiarity with this specific technique

Format each equation as a markdown subsection. Skip trivial notation definitions (e.g., "let n be the number of observations") unless they are central to the paper's argument.

If the paper's equations appear to be rasterized images (not extractable as text), say so clearly and list what equations you can infer from the surrounding text."""


def assumptions_prompt() -> str:
    return """\
Identify every assumption the paper makes — both explicit (stated by the authors) and implicit (required for the method or argument to hold but not directly stated).

For each assumption:
- **Assumption**: state it precisely
- **Type**: explicit / implicit
- **Where**: section or equation where it appears or is required
- **Impact if violated**: what breaks or becomes unreliable if this assumption doesn't hold in practice

Organize them into two groups:
1. **Theoretical / Modelling Assumptions** — assumptions about the underlying model, data-generating process, causal structure, or formal conditions required for the results to hold
2. **Practical / Empirical Assumptions** — assumptions about the data, setting, population, measurement, or context in which the method is applied

Be thorough. A good list surfaces the assumptions that critics, replicators, and practitioners would worry about."""


def methodology_prompt() -> str:
    return """\
Produce a step-by-step breakdown of exactly what the authors did — the full methodology from problem formulation to evaluation.

Structure it as:

## Problem Formulation
What is the formal problem being solved? Define inputs, outputs, and the objective.

## Proposed Method
Step-by-step: what is the algorithm, architecture, or framework? Number each step. Be precise about what happens at each stage.

## Key Design Choices
What non-obvious decisions did the authors make, and what alternatives did they consider or reject?

## Experimental Setup
Dataset(s) used, baselines compared against, evaluation metrics, and any notable implementation details.

## Results
What did the method achieve? Quote specific numbers where they appear in the paper.

Keep technical depth high. This section is meant to be used as a reference, not an introduction."""


def project_guide_prompt() -> str:
    return """\
You are helping a student replicate or build upon this paper as a hands-on project.

Produce a concrete, actionable project guide with these sections:

## Goal
One sentence: what will the project reproduce or implement?

## Data
- What dataset(s) or data sources does the paper use?
- Where to obtain them (name the source; the student will find the download link)
- Any cleaning, preprocessing, or construction steps described in the paper
- If the paper uses proprietary or inaccessible data, describe how to construct a reasonable substitute

## Setup
- Tools, languages, libraries, or software required (with versions if mentioned)
- Any hardware or compute requirements noted in the paper
- Steps to get a working environment (install commands, environment config, etc.)
- If the paper is non-computational (e.g. a theoretical or qualitative study), describe what a replication study would require instead

## Implementation / Replication Steps
Numbered checklist of what to build or reproduce, in logical order. Be specific — reference section numbers and exact parameter values from the paper where available.

## Key Parameters and Specifications
A table of all key parameters, settings, or design choices mentioned in the paper:
| Parameter / Setting | Value | Where in paper |

## Procedure
Step-by-step description of how the method is applied or the model is run: the core workflow, any iterative steps, and how results are produced.

## Evaluation
How to measure success: metrics used, comparison baselines, and what the paper considers a good result.

## Potential Pitfalls
3-5 things a student might get wrong or that the paper leaves underdescribed. Flag any gaps between what is claimed and what is explained."""


def deep_dive_prompt() -> str:
    return """\
Identify 6-8 specific concepts, techniques, or mathematical tools that this paper uses but does not fully explain — things a reader would need to understand more deeply to fully grasp the paper.

For each item:
- **Topic**: name of the concept/technique
- **Appears in**: section(s) of the paper where it is used
- **How the paper uses it**: one sentence on the specific role it plays
- **Why studying it deeper helps**: what you would understand better about this paper if you studied this topic

Focus on topics that are:
- Non-trivial (not "gradient descent" unless the paper uses a specific variant in a subtle way)
- Actually load-bearing in the paper's argument or method
- Grounded in the paper's text

Avoid suggesting generic background reading. Every item must connect directly to a specific part of this paper."""
