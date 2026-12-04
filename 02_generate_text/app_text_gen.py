import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "deepseek-coder:1.3b"

# GENERATE AI TEXT

def generate_text(prompt, temperature=0.7, max_tokens=100):
    """
    Generate text using the Ollama API.

    Args:
        prompt (str): The input prompt for text generation.
        temperature (float): Sampling temperature for randomness.
        max_tokens (int): Maximum number of tokens to generate.

    Returns:
        str: Generated text from the model.
    """
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream" : False
        })
        result = response.json()
        return result.get("response", "No output")
    except Exception as e:
        return (f"Error: {e}")

def main():
    print("Welcome to the Ollama Text Generation App!")
    while True:
        prompt = input("Enter your prompt (or type 'exit' to quit): ")
        if prompt.lower() == 'exit':
            print("Exiting the app. Goodbye!")
            break
        temperature = float(input("Enter temperature (default 0.7): ") or 0.7)
        max_tokens = int(input("Enter max tokens (default 100): ") or 100)
        
        generated_text = generate_text(prompt, temperature, max_tokens)
        print(f"Generated Text:\n{generated_text}\n")
        


if __name__ == "__main__":
    main()