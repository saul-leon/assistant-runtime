# ChatGPT-OSS Minimal Runtime

---

## Requirements

Current implemention requires [llama.cpp server](https://github.com/ggml-org/llama.cpp/discussions/15396)

```bash
llama-server -m gpt-oss-20b.gguf --ctx-size 32768 --jinja -ub 4096 -b 4096 -ngl 99 -fa --port 8080
```

---

## Usage

Note: Edit your paths on each client

**Terminal Client**

```bash
python cli-terminal.py
```

**Server Client**

```bash
python run-server.py
```

---

## Tools

Use `tools/loader.py` to add new tools, see `tools/test_tools.py` for reference

---

## Notes
- [OpenAI Harmony Reference](https://cookbook.openai.com/articles/openai-harmony)