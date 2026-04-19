import argparse
import json
import os
import sys
import subprocess


from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def run_command(command):
    
def run_command(command: str):
    result = subprocess.run(
        command,
        shell=True,           
        capture_output=True,
        text=True
    )

    if not (err := result.stderr):
        return result.stdout
    else:
        return err

def read_file(file_path):
    with open(file_path,'r') as fr:
        data = fr.read()
    return data

def write_file(file_path,content):
    with open(file_path,'w') as fw:
        data = fw.write(content)
    return content

def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    messages=[{"role": "user", "content": args.p}]
    while True:
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages=messages,
            tools = [{
                        "type": "function",
                        "function": {
                            "name": "read_file",
                            "description": "Read and return the contents of a file",
                            "parameters": {
                            "type": "object",
                            "properties": {
                                "file_path": {
                                "type": "string",
                                "description": "The path to the file to read"
                                }
                            },
                            "required": ["file_path"]
                            }
                        }
                        },
                        {
                            "type": "function",
                            "function": {
                                "name": "write_file",
                                "description": "Write content to a file",
                                "parameters": {
                                "type": "object",
                                "required": ["file_path", "content"],
                                "properties": {
                                    "file_path": {
                                        "type": "string",
                                        "description": "The path of the file to write to"
                                        },
                                    "content": {
                                        "type": "string",
                                        "description": "The content to write to the file"
                                        }
                                }
                                }
                            }
                            },{
                                "type": "function",
                                "function": {
                                    "name": "run_command",
                                    "description": "Execute a shell command",
                                    "parameters": {
                                    "type": "object",
                                    "required": ["command"],
                                    "properties": {
                                        "command": {
                                        "type": "string",
                                        "description": "The command to execute"
                                        }
                                    }
                                    }
                                }
                            }])
        response = chat.choices[0]
        message = response.message
        messages.append(message)
        tools = message.tool_calls
        if not tools:
            print(message.content)
            break
        for tool in tools:
            function_name = tool.function.name
            arguments = json.loads(tool.function.arguments)

            if function_name == "read_file":
                result = read_file(arguments.get("file_path"))
            elif function_name == "write_file":
                result = write_file(arguments.get("file_path"),arguments.get("content"))
            elif function_name == "run_command":
                result = run_command(arguments.get('command'))
            else:
                result = f"Unknown function: {function_name}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool.id,
                "content": result
            })




    if not chat.choices or len(chat.choices) == 0:
        raise RuntimeError("no choices in response")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage
    # response = chat.choices[0]
    # tool = response.message.tool_calls
    # if tool:
    #     function_name = tool[0].function.name
    #     arguments = json.loads(tool[0].function.arguments)
    #     filepath = arguments['file_path']
    #     content = read_file(filepath)
    #     print(content)
    # else:
    #     print(response.message.content)





if __name__ == "__main__":
    main()