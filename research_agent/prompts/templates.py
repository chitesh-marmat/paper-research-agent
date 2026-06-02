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
3. **Variables** — define every symbol used: what it represents, its domain/shape/type
4. **Role in the paper** — where this equation is used and what it enables (e.g., "this is the training objective minimized in Section 3", "this defines the attention score used throughout the model")
5. **Intuition** — one sentence of plain-language intuition for someone who knows calculus/linear algebra but not this specific technique

Format each equation as a markdown subsection. Skip trivial notation definitions (e.g., "let n be the number of samples") unless they are central to the paper's method.

If the paper's equations appear to be rasterized images (not extractable as text), say so clearly and list what equations you can infer from the surrounding text."""


def assumptions_prompt() -> str:
    return """\
Identify every assumption the paper makes — both explicit (stated by the authors) and implicit (required for the method to work but not stated).

For each assumption:
- **Assumption**: state it precisely
- **Type**: explicit / implicit
- **Where**: section or equation where it appears or is required
- **Impact if violated**: what breaks if this assumption doesn't hold in practice

Organize them into two groups:
1. **Mathematical / Theoretical Assumptions** — assumptions about distributions, convergence, smoothness, etc.
2. **Practical / Empirical Assumptions** — assumptions about data, compute, the evaluation setting, etc.

Be thorough. A good list surfaces the assumptions that reviewers and practitioners would worry about."""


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
You are helping a student turn this paper into a working implementation project.

Produce a concrete, actionable project formation guide with these sections:

## Goal
One sentence: what will the implemented project do?

## Dataset
- What dataset(s) does the paper use?
- Where to download them (name the dataset; the student will find the source)
- Any preprocessing steps mentioned in the paper
- If the paper uses a private/synthetic dataset, describe how to construct an equivalent one

## Environment Setup
- Programming language and version used (infer from paper if not stated)
- Key libraries and frameworks (with version numbers if mentioned)
- Hardware requirements (GPU type, memory, training time estimates if mentioned)
- Suggested pip/conda install command

## Implementation Steps
Numbered checklist of what to build, in logical order. Be specific — not "implement the model" but "implement the encoder as a 3-layer Transformer with d_model=512, 8 attention heads (Section 3.2)".

## Key Hyperparameters
A table of all hyperparameters mentioned in the paper with their values:
| Hyperparameter | Value | Where in paper |

## Training Procedure
Step-by-step training loop description: loss function, optimizer, learning rate schedule, batch size, number of epochs/steps, any regularization or tricks.

## Evaluation Protocol
How to measure success: metrics, test sets, baselines to compare against.

## Potential Pitfalls
3-5 things a student might get wrong or that the paper glosses over. Flag any underdescribed parts."""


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
