# Resale Listing Analyzer

A local-first command-line tool that analyzes resale listings for eBay, Amazon, and similar
marketplaces. Give it an item description and it generates optimized titles, search keywords,
and a suggested price range using a local OpenAI-compatible LLM endpoint (Ollama by default).
Reports are saved locally as markdown files. No account, no subscription, and no listing data
leaves your machine.

Built and maintained by **Asdale Dynamics, LLC** (Indiana). Practical, beginner-friendly tools
for resellers, small businesses, and authors.

## Usage

### 1. Install

```bash
git clone <this-repo>
cd resale-listing-analyzer-cli
pip install -e .
```

### 2. Start a local model

With Ollama (the default endpoint is `http://localhost:11434/v1`):

```bash
ollama pull llama3
ollama serve
```

### 3. Analyze an item

```bash
resale-analyzer --item "Ninja blender, used, works well" --condition used --category "kitchen appliances"
```

Open the generated report:

```bash
ls reports/
cat reports/resale-report-ninja-blender-*.md
```

### 4. Use a different endpoint or model

```bash
resale-analyzer \
  --endpoint http://localhost:1234/v1 \
  --model qwen2.5 \
  --item "iPhone 12, 128GB, good condition" \
  --category electronics \
  --condition used
```

### 5. Run the tests

No API keys are required; tests spin up a mock endpoint locally.

```bash
python -m pytest
```

## What it produces

Each report contains:

- Three keyword-rich listing titles
- Comma-separated search keywords buyers use
- A suggested price range with short reasoning
- A one-line summary of why the listing should sell

## Configuration

Create `~/.resale-listing-analyzer/config.json` or set environment variables:

```json
{
  "endpoint": "http://localhost:11434/v1",
  "model": "llama3",
  "timeout": 30,
  "temperature": 0.3
}
```

Environment variables `RESELLER_ENDPOINT`, `RESELLER_MODEL`, `RESELLER_TIMEOUT`, and
`RESELLER_TEMPERATURE` override the config file and defaults.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.
