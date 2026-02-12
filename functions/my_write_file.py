import os
import stat
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a file in a specified directory relative to the working directory",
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
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    try:
        #print(f'Debug: working_directory: "{working_directory}", file_path: "{file_path}"')
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        #print(f'Debug: target_path: "{target_path}"')
        if os.path.isdir(target_path) is True:
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        # Will be True or False
        valid_target_file = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
        if valid_target_file is False:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        #print(f'Debug: Writing to file at "{target_path}"')
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        #print(f'Debug: Created directories up to "{os.path.dirname(target_path)}"')
        #print(f'Debug: Writing content of length {len(content)}')
        with open(target_path, "wb") as f:
            bytes_written = f.write(content.encode('utf-8'))
            if bytes_written != len(content):
                return f'Error: Could not write all content to "{file_path}"'
            f.close()
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: For "{file_path}": {e}'
    