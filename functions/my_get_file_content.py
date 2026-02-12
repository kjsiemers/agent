import os
import stat
import config
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns the content of a file in a specified directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path that limits file operations",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file within the working directory",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    
    #print(f'Debug: working_directory: "{working_directory}", file_path: "{file_path}"')
    working_dir_abs = os.path.abspath(working_directory)
    target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    #print(f'Debug: target_path: "{target_path}"')
    if os.path.isfile(target_path) is False:
        print(f'Error: File not found or is not a regular file: "{file_path}"')
        return
    # Will be True or False
    valid_target_file = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
    if valid_target_file is False:
        print(f'Error: Cannot read "{file_path}" as it is outside the permitted working directory')
        return
    try:
        with open(target_path, "r") as f:
            content = f.read(MAX_CHARS)
            # After reading the first MAX_CHARS...
            if f.read(1) != '':
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            print(content)
            #print(f"content is {len(content)} bytes")
            f.close()
    except Exception as e:
        print(f'Error: Could not access "{file_path}": {e}')
    