import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file in a specified working directory",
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
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Arguments to pass to the Python file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        #print(f'Debug: working_directory: "{working_directory}", file_path: "{file_path}"')
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        #print(f'Debug: target_path: "{target_path}"')
        if os.path.isfile(target_path) is False:
            return f'Error: "{file_path}" does not exist or is not a regular file'
        # Will be True or False
        valid_target_file = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
        if valid_target_file is False:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        #print(f'Debug: Writing to file at "{target_path}"')
        extension = os.path.splitext(file_path)[1].lower()
        #print(f'Debug: extension: "{extension}"')
        if extension != '.py':
            return f'Error: "{file_path}" is not a Python file'
        run_list = ['python', target_path]
        if args is not None:
            run_list.extend(args)
        #print(f'Debug: run_list: "{run_list}"')
        compleded_obj = subprocess.run(
            run_list, 
            cwd=working_dir_abs,
            capture_output=True, 
            timeout=30, 
            text=True
        )
        output = []
        if compleded_obj.returncode != 0:
            output.append(f'Error: Process exited with code {compleded_obj.returncode}: {compleded_obj.stderr}')
        # Checking if both stdout and stderr were empty
        if not compleded_obj.stdout and not compleded_obj.stderr:
            output.append(f'Error: No output produced')
        if compleded_obj.stdout:
            output.append(f'STDOUT:\n{compleded_obj.stdout}')
        if compleded_obj.stderr:
            output.append(f'STDERR:\n{compleded_obj.stderr}')
        return "\n".join(output)
    except Exception as e:
        return f'Error: For "{file_path}": {e}'
    