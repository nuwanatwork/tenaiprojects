import sys
from ollama_tool_call import run_ollama

if __name__ == "__main__":
    query = "What's the weather like in Surrey, BC right now?"
    
    # print("Claude:", run_claude(query))
    try:
        print("Ollama:", run_ollama(query, host="http://localhost:11434"))
    except ConnectionError as error:
        print(
            f"{error}\nStart the Ollama server with `ollama serve`, then run this app again.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    
    
    query = "What's the time in Seattle, WA?"
        
    # print("Claude:", run_claude(query))
    try:
        print("Ollama:", run_ollama(query, host="http://localhost:11434"))
    except ConnectionError as error:
        print(
            f"{error}\nStart the Ollama server with `ollama serve`, then run this app again.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    

    query = "What's the current time in Eucla, Western Australia?"
        
    # print("Claude:", run_claude(query))
    try:
        print("Ollama:", run_ollama(query, host="http://localhost:11434"))
    except ConnectionError as error:
        print(
            f"{error}\nStart the Ollama server with `ollama serve`, then run this app again.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    