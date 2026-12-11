# LLM File Assistant

A Python-based LLM-powered file assistant that can read, search, list,
and write files using tool/function calling.

The project is designed as a practical demonstration of how an LLM can
interact with local filesystem capabilities through controlled Python
tools.

## Features

### Core File System Tools

The project provides four filesystem tools in `fs_tools.py`:

-   **`read_file(filepath)`**
    -   Reads `.pdf`, `.txt`, and `.docx` files.
    -   Extracts text content.
    -   Returns structured metadata such as filename, extension, size,
        and modification date.
    -   Handles invalid paths and unsupported file types gracefully.
-   **`list_files(directory, extension=None)`**
    -   Lists files in a directory.
    -   Optionally filters files by extension.
    -   Returns file metadata.
-   **`write_file(filepath, content)`**
    -   Writes text content to a file.
    -   Creates parent directories automatically.
    -   Returns a structured success/failure response.
-   **`search_in_file(filepath, keyword)`**
    -   Performs a case-insensitive keyword search.
    -   Returns the number of matches and surrounding context for each
        match.
    -   Reuses `read_file()` so supported PDF, TXT, and DOCX files can
        be searched.

### LLM Integration

`llm_file_assistant.py` connects the filesystem tools to an LLM using
function/tool calling.

The current implementation uses an OpenAI-compatible client configured
to communicate with **OpenRouter**:

``` python
client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)
```

The assistant can decide when to call filesystem tools based on a user's
natural-language request.

Example requests:

``` text
What files are in the files folder?
```

``` text
Read the resume of John Doe.
```

``` text
Find resumes mentioning Python experience.
```

``` text
Create a summary file for John Doe's resume.
```

## Architecture

``` text
                         User
                           |
                           v
                    +-------------+
                    |   main.py   |
                    +------+------+
                           |
                           v
              +-------------------------+
              | llm_file_assistant.py   |
              |                         |
              | LLM + tool definitions  |
              | Tool execution loop      |
              +------------+------------+
                           |
                    Tool/function call
                           |
                           v
                    +-------------+
                    | fs_tools.py |
                    +------+------+
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
         read_file     list_files   search_in_file
             |             |             |
             +-------------+-------------+
                           |
                           v
                    Local filesystem
                           |
                           v
                      Tool result
                           |
                           v
                         LLM
                           |
                           v
                     Final answer
```

## Project Structure

``` text
llm-file-assistant/
|
├── files/                    # Input files/resumes
|
├── output/                   # Generated files
|
├── fs_tools.py               # Filesystem tool implementations
├── llm_file_assistant.py     # LLM integration and tool-calling loop
├── main.py                   # CLI entry point
├── test_fs_tools.py          # Basic filesystem tool tests
|
├── requirements.txt          # Python dependencies
├── .env                      # API key - DO NOT COMMIT
├── .gitignore
└── README.md
```

> **Note:** The virtual environment (`venv/`) should not be committed to
> source control. It should be recreated locally from
> `requirements.txt`.

## Requirements

-   Python 3.10+ recommended
-   An OpenRouter API key
-   Internet connection for hosted LLM access

Python dependencies:

``` text
openai
python-dotenv
pypdf
python-docx
```

## Installation

### 1. Clone or copy the project

``` bash
git clone <your-repository-url>
cd LLM-Powered File System Assistant
```

Or open the project directory directly if you already have the source
code.

### 2. Create a virtual environment

Windows PowerShell:

``` powershell
python -m venv venv
```

Activate it:

``` powershell
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

``` bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project root:

``` env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

Do not hard-code API keys in Python source code.

Do not commit `.env` to Git.

## Running the Application

Start the CLI:

``` bash
python main.py
```

You should see:

``` text
===================================
      LLM File Assistant
===================================
Type 'exit' to quit.

You:
```

Enter a natural-language request.

For example:

``` text
You: What files are in the files folder?
```

The LLM can request the `list_files` tool. The Python application
executes it, sends the result back to the LLM, and the LLM produces the
final response.

Type:

``` text
exit
```

or:

``` text
quit
```

to stop the application.

## How Tool Calling Works

The assistant follows a tool-calling loop:

``` text
1. User sends a request
        |
        v
2. LLM receives the request and available tools
        |
        v
3. LLM decides whether a tool is required
        |
        +---- No ----> Return final answer
        |
        +---- Yes
                |
                v
4. LLM returns a tool call and arguments
                |
                v
5. Python executes the requested function
                |
                v
6. Tool result is added to the conversation
                |
                v
7. LLM receives the tool result
                |
                v
8. LLM produces another tool call or final answer
```

This loop allows the assistant to perform multi-step operations.

For example:

``` text
Create a summary file for john_doe.pdf
```

can result in:

``` text
read_file("files/john_doe.pdf")
        |
        v
LLM generates summary
        |
        v
write_file("output/john_doe_summary.txt", summary)
        |
        v
Final response
```

## Tool Definitions

The LLM is given schemas describing the available functions.

For example:

``` python
{
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read a PDF, TXT, or DOCX file...",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string"
                }
            },
            "required": ["filepath"]
        }
    }
}
```

The LLM does not directly execute Python code. It requests a tool call,
and the application executes the corresponding Python function.

The mapping is maintained by:

``` python
TOOL_FUNCTIONS = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file
}
```

## File Access and Security

The filesystem layer should be treated as the security boundary.

The project defines:

``` python
BASE_DIR = Path(__file__).resolve().parent
RESUME_DIR = BASE_DIR / "files"
OUTPUT_DIR = BASE_DIR / "output"
```

For a production version, filesystem operations should be restricted so
that:

-   Resume/input files can be read and searched.
-   Generated files can be written only under `output/`.
-   The LLM cannot access arbitrary paths on the host machine.
-   Path traversal such as `../../some_sensitive_file` is rejected.
-   Generated files cannot overwrite source resumes unless explicitly
    permitted.

The LLM's system prompt is useful for guiding behavior, but **path
validation in `fs_tools.py` should enforce the actual security
boundary**.

## Testing the Filesystem Tools

Run:

``` bash
python test_fs_tools.py
```

The test script exercises:

1.  `list_files()`
2.  `read_file()`
3.  `search_in_file()`
4.  `write_file()`

Example output:

``` text
--- LIST FILES ---
...

--- READ FILE ---
...

--- SEARCH ---
...

--- WRITE ---
{'success': True, ...}
```

## Supported File Types

  Extension     Read   Search   Write
  ----------- ------ -------- -------
  `.pdf`         Yes      Yes      No
  `.txt`         Yes      Yes     Yes
  `.docx`        Yes      Yes      No

`write_file()` currently writes text content, so generated summaries are
normally stored as `.txt` files.

## Error Handling

The filesystem tools return structured dictionaries rather than allowing
most filesystem errors to crash the application.

Example:

``` json
{
    "success": false,
    "error": "File not found: files/example.pdf"
}
```

Successful operations return structured information such as:

``` json
{
    "success": true,
    "path": "output/summary.txt",
    "message": "File written successfully"
}
```

This makes tool results easier for the LLM to interpret.

## Example Use Cases

### List resumes

``` text
List all resumes in the files folder.
```

### Filter by extension

``` text
Show me all PDF files in the files folder.
```

### Read a resume

``` text
Read Shreyas_Thakare_Resume.pdf and summarize it.
```

### Search resumes

``` text
Find resumes mentioning React.
```

### Search for a specific technology

``` text
Which resumes mention Python and show the matching context?
```

### Generate a summary

``` text
Create a summary file for Shreyas_Thakare_Resume.pdf.
```

## Limitations

This is an educational/project implementation and has several
limitations:

-   PDF text extraction depends on the PDF containing extractable text.
    Scanned/image-only PDFs may require OCR.
-   The entire extracted file content may be passed to the LLM, which
    can become expensive or exceed context limits for very large
    documents.
-   Free hosted LLM models can have rate limits and may vary in
    tool-calling reliability.
-   The current CLI is single-user and local.
-   There is no authentication or multi-user access control.
-   Filesystem security should be strengthened before exposing the
    application through a web server.
-   There is no persistent conversation history between application
    runs.
-   There is no vector database or retrieval system for large
    collections of resumes.

## Learning Objectives

This project demonstrates several important concepts:

-   Python filesystem programming
-   PDF and DOCX text extraction
-   Structured tool design
-   LLM function/tool calling
-   Agentic execution loops
-   JSON schemas
-   API integration
-   Environment variable management
-   Error handling
-   Filesystem security and sandboxing

The most important architectural concept is:

``` text
LLM
 |
 | tool call
 v
Python function
 |
 | tool result
 v
LLM
 |
 v
Final response
```

The LLM decides **what needs to be done**, while Python performs the
actual filesystem operation.

## Security Notice

Never commit API keys, passwords, tokens, or other secrets to Git.

Your `.gitignore` should include:

``` gitignore
.env
venv/
__pycache__/
*.pyc
```

If an API key is accidentally exposed in a ZIP file, Git repository,
screenshot, or other shared location, revoke it and create a new key.
