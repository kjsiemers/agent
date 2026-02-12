import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function

def main():

    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("API Key is empty!")
    
    client = genai.Client(api_key=api_key)
    messages = [
        types.Content(
            role="user", 
            parts=[types.Part(text=args.user_prompt)],
        )
    ]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    # Call the model multiple times to see how it handles function calls and responses
    for _ in range(20):
        # call the model, handle responses, etc.
        response = generate_content(client, messages, args.verbose)
        line = response.splitlines()[0] if response else ""
        if line.startswith("Responses:"):
            print(response)
            exit(0)
    #if we get here, it means the model didn't stop after 20 iterations, which is unexpected
    print("Model did not stop after 20 iterations, which is unexpected.")
    exit(1)

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model='gemini-2.5-flash', 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt
        )
    )

    if not response.usage_metadata:
        raise RuntimeError("usage_metadata is empty!")
    if verbose:
        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count
        #total_tokens = response.usage_metadata.total_token_count
        #print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")

    #can be None or a list:
    if not response.function_calls: 
        return f"Responses:\n{response.text}"

    
    if response.candidates is not None and len(response.candidates) > 0: 
        #print(f"Model candidate response: {response.candidates}")
        for i in range(len(response.candidates)): 
            if response.candidates[i].content is not None:
                messages.append(response.candidates[i].content)
    
    function_call_results_list = []
    function_responses = []
    for func in response.function_calls:
        #print(f"Function name: {func.name}({func.args})") 
        function_call_result = call_function(func, verbose)
        if function_call_result.parts == []:
            raise RuntimeError("Error:function_call_result is empty!")
        if function_call_result.parts[0].function_response.response is None:
            raise RuntimeError("Error:function_response is empty!")

        function_call_results_list.append(function_call_result.parts[0].function_response.response)
        function_responses.append(function_call_result.parts[0])
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}") 
    
    # Append function call results to messages
    messages.append(
        types.Content(
            role="user", 
            parts=function_responses
        )
    )

if __name__ == "__main__":
    main()