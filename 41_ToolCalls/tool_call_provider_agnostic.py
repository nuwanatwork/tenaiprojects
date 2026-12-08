import json
from datetime import datetime
from pydantic import BaseModel, Field
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# 1. Define the schema once
class GetWeather(BaseModel):
    """Get the current weather for a given location."""
    location: str = Field(description="City and province/state, e.g. Surrey, BC")
    unit: str = Field(default="celsius", description="celsius or fahrenheit")

# 2. Define the actual Python function
def get_weather(location: str, unit: str = "celsius") -> str:
    return json.dumps({"location": location, "temperature": "12", "unit": unit, "condition": "cloudy"})

# 3. Define another schema and function for getting the current time
class GetTime(BaseModel):
    """Get the current time for a given location."""
    location: str = Field(description="IANA time zone, e.g. America/Vancouver")

def get_time(location: str) -> str:
    try:
        timezone = ZoneInfo(location)
    except ZoneInfoNotFoundError as error:
        raise ValueError(f"Unknown IANA time zone: {location!r}") from error

    current_time = datetime.now(timezone)
    return json.dumps(
        {
            "location": location,
            "time": current_time.isoformat(timespec="seconds"),
            "timezone": timezone.key,
        }
    )


# Map tool names to their Pydantic model and function
TOOL_REGISTRY = {
    "GetWeather": (GetWeather, get_weather),
    "GetTime": (GetTime, get_time),
}


def execute_tool(name: str, raw_args: dict | str) -> str:
    """Validates arguments with Pydantic and executes the function."""
    schema_cls, func = TOOL_REGISTRY[name]
    
    # Validate inputs regardless of whether the LLM returned a dict or JSON string
    if isinstance(raw_args, str):
        validated_args = schema_cls.model_validate_json(raw_args)
    else:
        validated_args = schema_cls.model_validate(raw_args)
        
    return func(**validated_args.model_dump())

