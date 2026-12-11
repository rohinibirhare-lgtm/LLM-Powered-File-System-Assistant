import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from fs_tools import (
    read_file,
    list_files,
    write_file,
    search_in_file
)

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise RuntimeError(
        "OPENROUTER_API_KEY was not found in .env"
    )


client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
                    "description": (
                        "Read a PDF, TXT, or DOCX file and return "
                        "its text content and metadata."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filepath": {
                                "type": "string",
                                "description": "Path to the file"
                            }
                        },
                        "required": ["filepath"]
                    }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": (
                "List files in a directory and optionally "
                "filter by extension."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Directory path"
                    },
                    "extension": {
                        "type": "string",
                        "description": (
                            "Optional extension such as .pdf"
                        )
                    }
                },
                "required": ["directory"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "write_file",
                "description": (
                    "Write text content to a file. "
                    "Creates parent directories if needed."
                ),
                "parameters": {
                    "type": "object",
                
                    "properties": {
                        "filepath": {
                            "type": "string",
                            "description": "Output file path"
                        },
                        "content": {
                            "type": "string",
                            "description": "Content to write"
                        }
                    },
                    "required": [
                        "filepath",
                        "content"
                    ]
                }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "search_in_file",
                    "description": (
                        "Search for a keyword inside a PDF, TXT, "
                        "or DOCX file. Search is case-insensitive "
                        "and returns surrounding context."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filepath": {
                                "type": "string",
                                "description": "File to search"
                            },
                            "keyword": {
                                "type": "string",
                                "description": "Keyword to search for"
                            }
                        },
                        "required": [
                            "filepath",
                            "keyword"
                        ]
                    }
        }
    }
]

TOOL_FUNCTIONS = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file
}

def execute_tool(name, arguments):
    function = TOOL_FUNCTIONS.get(name)

    if not function:
        return {
            "success": False,
            "error": f"Unknown tool: {name}"
        }

    try:
        return function(**arguments)

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def ask_assistant(user_query: str):

    messages = [
        {
            "role": "system",
            "content": """
                You are a file assistant.

                You help users work with resume files.

                You have access to filesystem tools for:
                - listing files
                - reading files
                - searching files
                - writing files

                Use tools whenever the user's request requires
                accessing or modifying files.

                Do not pretend to have read a file unless the
                read_file tool actually returned its contents.

                When summarizing resumes, only use information
                found in the files.
            """
        },
        {
            "role": "user",
            "content": user_query
        }
    ]

    while True:

        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        message = response.choices[0].message

        if not message.tool_calls:
            return message.content

        messages.append(message)

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            print(
                f"\nCalling tool: {tool_name}"
            )

            print(
                f"Arguments: {arguments}"
            )

            result = execute_tool(
                tool_name,
                arguments
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })