import requests
OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL = "deepseek-coder:1.3b"

# Generate code
def gen_code(prompt):
    full_prompt = f"""you are a expert in coding and programming. 
    you are given a prompt and you need to generate code based on that prompt.
    Task: {prompt}
    """
    
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": full_prompt,
            "max_tokens": 500,
            "stream": False,
        }
    )
    
    return response.json()["response"]

def main():
    while True:
        user_prompt = input("Enter your coding prompt (or type 'exit' to quit): ")
        if user_prompt.lower() == 'exit':
            break
        
        code = gen_code(user_prompt)
        print(code)
        
if __name__ == "__main__":
    main()