import ollama
from tool_call_provider_agnostic import TOOL_REGISTRY, execute_tool

def run_ollama(
    prompt: str,
    model_name: str = "llama3.2",
    host: str | None = None,
) -> str:
    client = ollama.Client(host=host)

    # Format Pydantic models for Ollama
    tools = [
        {
            "type": "function",
            "function": {
                "name": model.__name__,
                "description": model.__doc__ or "",
                "parameters": model.model_json_schema(),
            },
        }
        for model, _ in TOOL_REGISTRY.values()
    ]
    
    messages = [{"role": "user", "content": prompt}]

    while True:
        response = client.chat(
            model=model_name,
            messages=messages,
            tools=tools,
        )

        msg = response.message
        messages.append(msg)

        # Stop if Ollama didn't request any tools
        if not msg.tool_calls:
            return msg.content or ""

        # Execute every requested tool and append results as "tool" role messages
        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = tool_call.function.arguments  # Ollama returns a dict
            
            result_str = execute_tool(fn_name, fn_args)
            
            messages.append({
                "role": "tool",
                "tool_name": fn_name,
                "content": result_str,
            })

