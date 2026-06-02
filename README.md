# Paper Research Agent

A personal CLI tool for deeply understanding research papers. The goal is not just to summarize — it is to break a paper down into every layer a technically sharp reader needs: what the authors did, why they made the choices they did, what the math actually means, what assumptions could break the method, and how to turn it into a working project.

---

## Why I Built This

Reading a research paper well takes time — not just skimming the abstract and results, but actually understanding the method, the math, the assumptions baked in, and whether you could reproduce it. I found myself doing the same mental work every time:

- What is this paper actually doing, step by step?
- What do these equations mean and why are they designed this way?
- What does this method quietly assume, and when would it break?
- How would I turn this into a working implementation?
- What background concepts am I missing that would make this click?

This tool automates that process. It runs the full paper through a set of focused analysis passes and produces structured notes that cover every one of those questions — so the time spent reading goes into understanding and judgment, not repetitive extraction.

---

## Philosophy

Most paper-reading tools stop at summarization. This tool goes further by running six specialized analysis passes over the full paper text, each focused on a different dimension of understanding:

1. **Summary** — Plain-language explanation + dense technical summary + key contributions
2. **Methodology** — Step-by-step breakdown of exactly what the authors did, from problem formulation to evaluation
3. **Equations** — Every significant equation: what it defines, what each symbol means, its role in the paper, and one-line intuition
4. **Assumptions** — Both explicit and implicit assumptions, organized into mathematical/theoretical vs practical/empirical, with impact analysis if each is violated
5. **Project Guide** — Actionable implementation guide: dataset, environment setup, numbered implementation steps, hyperparameter table, training procedure, evaluation protocol, and pitfalls
6. **Go Deeper** — 6–8 specific concepts the paper uses but doesn't fully explain, with direct pointers to where they appear and why understanding them matters for this paper

---

## Reader Profile — Personalized Output

Every analysis pass is conditioned on a **user profile** defined in `research_agent/user_profile.py`. This is what makes the outputs genuinely useful rather than generic — instead of producing one-size-fits-all explanations, the model is told exactly who it is writing for: your background, your domain knowledge, what you already know, and what you don't need explained from scratch.

For example, a profile might specify that the reader is comfortable with standard mathematical notation but is new to transformer architectures — so the model skips explaining what a dot product is but does explain why multi-head attention uses separate projection matrices. Or it might say the reader is a systems engineer with no ML background, so every algorithm gets grounded in concrete compute terms.

**To personalize it for yourself**, edit `research_agent/user_profile.py` and describe your background, the fields you work in, and the level of explanation you find useful. That description is prepended to every prompt — all six analysis passes adapt to it automatically.

---

## How It Works

```
PDF
 │
 ▼
markitdown ──────────────────────► Full paper markdown
 │
 ├─► section_parser ──────────────► Section names (Abstract, Methods, Results…)
 │
 ├─► image_extractor (PyMuPDF) ───► Raster figures → images/ + vector-only warnings
 │
 └─► 6 LLM passes (sequential)
      │
      ├─ Summarizer        ──► Plain-language + technical summary + key contributions
      ├─ Methodology       ──► Step-by-step breakdown, design choices, results
      ├─ Equations         ──► Every equation: symbols, role, intuition
      ├─ Assumptions       ──► Explicit + implicit, impact if violated
      ├─ Project Guide     ──► Dataset, setup, implementation steps, pitfalls
      └─ Deep Dive         ──► 6–8 load-bearing concepts to study further
           │
           ▼
      writer.py
           │
           ├─► paper.md
           ├─► summary.md
           ├─► study_notes.md
           └─► project_guide.md
```

For a detailed breakdown of each step see [PIPELINE.md](PIPELINE.md).

---

## Output

Each processed paper gets its own folder: `output/<paper-slug>/`

| File | Contents |
|------|----------|
| `paper.md` | Full paper as clean markdown |
| `summary.md` | Plain-language + technical summary, key contributions |
| `study_notes.md` | Summary, methodology, equations, assumptions, go-deeper — all in one study reference |
| `project_guide.md` | Dataset, setup, implementation steps, hyperparameters, training procedure, evaluation, pitfalls |
| `images/` | Extracted figures, embedded in the notes above |

---

## Setup

```bash
git clone https://github.com/chiteshmarmat/paper-research-agent
cd paper-research-agent

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env — set PROVIDER and the matching API key
```

---

## Usage

```bash
# Drop a PDF into input/ then:
python main.py process                        # pick interactively from input/
python main.py process path/to/paper.pdf      # or pass a path directly

# Options
python main.py process --field "optimization"  # tune prompts to the research domain (default: machine learning)
python main.py process --deep                  # use the more capable model per provider
python main.py process --vision                # describe extracted figures via vision API

# Browse results
python main.py list                            # list all processed papers
python main.py show <slug>                     # print study_notes.md
python main.py show <slug> --file summary.md   # print any output file
```

---

## Providers

Set `PROVIDER` in `.env` to switch models. Only the active provider needs an API key.

| Provider | Default model | `--deep` model |
|----------|--------------|----------------|
| `claude` (default) | claude-sonnet-4-6 | claude-opus-4-8 |
| `openai` | gpt-4o-mini | gpt-4o |
| `gemini` | gemini-2.0-flash | gemini-2.5-pro |
| `groq` | llama-3.3-70b-versatile | llama-3.3-70b-versatile |
| `deepseek` | deepseek-chat | deepseek-reasoner |

Vision figure descriptions (`--vision`) are supported on Claude, OpenAI, Gemini, and Groq. DeepSeek does not support vision on its standard models.
