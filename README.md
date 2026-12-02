# LLM-Powered File System Assistant

A Python command-line assistant that uses OpenAI function calling to read and search fictional resumes and write summaries.

## Setup

Use Python 3.10 or later. Run these commands from the project folder in Bash.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
read -rsp 'OpenAI API key: ' OPENAI_API_KEY
export OPENAI_API_KEY
printf '\n'
```

The assistant defaults to `gpt-4.1-mini`. Set `OPENAI_MODEL` or pass `--model` to select a different function-calling model available to your account. Resume text returned by tools is sent to the API. Use the fictional resumes provided for the demo.

## Run the assignment examples

```bash
python llm_file_assistant.py --trace "Read all resumes in the resumes folder"
python llm_file_assistant.py --trace "Find resumes mentioning Python experience"
python llm_file_assistant.py --trace "Create a summary file for resume_john_doe.pdf"
ls output
```

Each invocation starts a new conversation. The trace prints the tool name and path. The assistant reads from `resumes/` and writes requested summaries under `output/` as TXT or Markdown.

## Tool contracts

| Tool | Result |
| --- | --- |
| `read_file(filepath)` | Extracted text and file metadata, or a structured error. Supports UTF-8 TXT, text-layer PDF, and body paragraphs and tables in DOCX. |
| `list_files(directory, extension=None)` | A list of immediate files with metadata. Extension matching is case-insensitive. Direct calls raise a filesystem error for an inaccessible directory. |
| `write_file(filepath, content)` | Success and metadata, or a structured error. Creates parent directories and replaces the destination on a successful write. |
| `search_in_file(filepath, keyword)` | Literal, case-insensitive matches with character offsets and surrounding text. Zero matches is a successful search. |

Metadata includes the file name, path, extension, byte size, and UTC modification time. The LLM integration uses strict function schemas, validates arguments locally, and returns tool results to the model by call ID. See the [OpenAI function-calling guide](https://developers.openai.com/api/docs/guides/function-calling).
