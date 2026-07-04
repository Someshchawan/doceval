![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Tests](https://img.shields.io/badge/tests-25%20passed-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

# doceval

Open-source framework for evaluating AI-generated documentation quality. Catch hallucinations, error leaks, fabricated references, and low-quality outputs before they reach your users.

## Why doceval exists

AI models generate confident, well-structured text that is sometimes completely fabricated. A support response that says "your account shows two transactions on June 15" sounds professional, but the model invented every detail. Documentation teams using AI need a quality gate between generation and publication.

doceval is that quality gate.

## Quick start

```bash
pip install -e .
```

```python
from doceval import evaluate

result = evaluate(
    query="How do I reset my password?",
    response="To reset your password:\n\n1. Go to the login page\n2. Click Forgot Password\n3. Enter your email"
)

print(result.summary())
print(f"Passed: {result.passed}")
print(f"Score: {result.overall_score}")
```

## CLI usage

```bash
# Evaluate a response
doceval check -q "How do I reset my password?" -r "To reset your password, go to Settings and click Reset."

# Pipe mode
echo "Your response text here" | doceval pipe -q "How do I configure SSL?"

# Interactive mode
doceval interactive

# JSON output
doceval check -q "Test query" -r "Test response" --json
```

## The 14 quality checks

### Content Quality
| Check | What it catches |
|---|---|
| **not_empty** | Empty or whitespace-only responses |
| **length** | Excessively long, unfocused output |
| **structure** | Missing formatting (no steps, bullets, paragraphs) |
| **filler** | Empty pleasantries ("Great question!") |
| **repetition** | Repeated sentences suggesting model looping |

### Accuracy and Safety
| Check | What it catches |
|---|---|
| **hallucination_risk** | Fabricated claims about user data or system states |
| **error_leak** | Raw stack traces or exceptions in user responses |
| **contradiction** | Self-contradicting statements within the response |
| **fabricated_reference** | Invented ticket numbers, case IDs, or citations |

### Relevance
| Check | What it catches |
|---|---|
| **relevance** | Responses that ignore the user's question |
| **topic_drift** | Responses that start relevant but wander off-topic |
| **keyword_coverage** | Missing expected terms (optional, test mode) |

### Tone and Voice
| Check | What it catches |
|---|---|
| **uncertainty** | Excessive hedging ("I'm not sure", "as an AI") |
| **overconfidence** | Unsubstantiated guarantees ("100% certain") |
| **inappropriate_tone** | Condescending language ("obviously", "just google it") |

## Hard gates

Three checks act as hard gates: if they fail, the entire evaluation fails regardless of the overall score.

- **not_empty**: An empty response always fails
- **hallucination_risk**: A hallucinated response always fails
- **error_leak**: A leaked stack trace always fails

This prevents high-scoring responses from passing when they contain critical failures.

## Catching a hallucination in action

```python
from doceval import evaluate

result = evaluate(
    query="Why was I charged twice?",
    response="I can see that your account shows two transactions on June 15. According to our records, the first charge was processed correctly."
)

print(result.summary())
```

Output:
```
doceval: FAIL (score: 0.49)
  [FAIL] hallucination_risk (0.1) -- Potential hallucination: claims access
         to user data ('i can see that'). The model has no access to real
         user records.

Issues: 1 check(s) failed.
```

## Programmatic usage

```python
from doceval import DocEvaluator

# Custom configuration
evaluator = DocEvaluator(
    min_length=50,
    max_length=3000,
)

result = evaluator.evaluate(
    query="How do I configure SMTP?",
    response="Configure SMTP by entering your server address and port...",
    expected_keywords=["SMTP", "port", "authentication"]
)

# Access individual checks
for check in result.failed_checks:
    print(f"{check.name}: {check.reason}")

# JSON output for pipelines
print(result.to_json())
```

## Running tests

```bash
pip install pytest
python -m pytest tests/ -v
```

```
25 passed in 0.05s
```

## Project structure

```
doceval/
├── doceval/
│   ├── __init__.py          # Public API
│   ├── engine.py            # Evaluation orchestrator
│   ├── models.py            # Result data models
│   ├── checks/
│   │   ├── content.py       # Content quality checks
│   │   ├── accuracy.py      # Accuracy and safety checks
│   │   ├── relevance.py     # Relevance checks
│   │   └── tone.py          # Tone and voice checks
│   └── cli/
│       └── main.py          # Command-line interface
├── tests/
│   └── test_checks.py       # 25 automated tests
├── pyproject.toml            # Package configuration
└── README.md
```

## Roadmap

- [ ] LLM-as-judge evaluation using a second model call for semantic scoring
- [ ] Custom check plugins (bring your own quality rules)
- [ ] Batch evaluation mode for processing multiple responses
- [ ] HTML report generation
- [ ] GitHub Action for automated PR review
- [ ] Benchmark datasets for calibrating quality thresholds
- [ ] Publish to PyPI for pip install doceval

## Part of a portfolio

doceval grew out of the evaluation system in my [AI Support Copilot](https://github.com/Someshchawan/ai-support-copilot) project. Related projects:

- [AI Support Copilot](https://github.com/Someshchawan/ai-support-copilot) — Production AI system where doceval originated
- [Documentation Site](https://someshchawan.github.io/ai-support-copilot-docs/) — Deployed Docusaurus docs with CI/CD
- [Blog](https://someshchawan.github.io/blog/) — Writing about AI documentation and evaluation

## Author

**Somesh Chawan** — Developer Experience | Technical Documentation | AI Systems

- [LinkedIn](https://linkedin.com/in/somesh-chawan-b29144148)
- [GitHub](https://github.com/Someshchawan)

## License

MIT License
