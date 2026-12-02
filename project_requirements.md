Brief
Learning Objectives :
    1.Understand LLM function calling/tool use
    2.Implement structured tool interfaces
    3.Handle file I/O operations programmatically
    4.Parse and validate documents

Assignment Requirements

Part A: Core File System Tools (60%)

Create a Python module fs_tools.py with the following tools:

1.read_file(filepath: str) → dict
    a.Read resume files (PDF, TXT, DOCX)
    b.Extract text content
    c.Return structured response with content and metadata
    d.Handle errors gracefully

2.list_files(directory: str, extension: str = None) → list
    a.List all files in a directory
    b.Filter by extension (e.g., .pdf, .txt)
    c.Return file metadata (name, size, modified date)

3.write_file(filepath: str, content: str) → dict

    a.Write content to file
    b.Create directories if needed
    c.Return success/failure status

4.search_in_file(filepath: str, keyword: str) → dict

    a.Search for keywords in file content
    b.Return matches with context (surrounding text)
    c.Case-insensitive search

Part B: LLM Integration (40%)

Create llm_file_assistant.py:

    - Integrate tools with an LLM (OpenAI/Anthropic/etc.)
    - LLM should be able to call tools based on user queries
    - Example queries:
        - “Read all resumes in the resumes folder”
        - “Find resumes mentioning Python experience”
        - “Create a summary file for resume_john_doe.pdf”

