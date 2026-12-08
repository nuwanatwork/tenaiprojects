import json
from datetime import datetime
from pydantic import BaseModel, Field
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from typing import Annotated
from pydantic import Field, TypeAdapter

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

# 5. Single source of truth for schema, defaults, and validation
# Another way to implement the tool call is to use Pydantic's 
# TypeAdapter to generate the JSON schema directly from the function signature. 
# This approach allows you to define the function with type hints and 
# Pydantic will handle the validation and schema generation for you.
class GetCurrentDatetime(BaseModel):
    """Returns the current date and time formatted according to the specified format."""
    date_format: str = Field(
        default="%Y-%m-%d %H:%M:%S",
        min_length=1,  # Replaces your manual `if not date_format` ValueError check
        description="A string specifying the format of the returned datetime. Uses Python's strftime format codes."
    )

# 6. Clean business logic
def get_current_datetime(date_format: str = "%Y-%m-%d %H:%M:%S") -> str:
    return datetime.now().strftime(date_format)

# 7. Auto-generate the exact Claude schema you wrote above
claude_schema = {
    "name": "get_current_datetime",
    "description": GetCurrentDatetime.__doc__,
    "input_schema": GetCurrentDatetime.model_json_schema(),
}



# # 4. Define a schema and function for getting the current date and time
# # This is a better example of a tool that takes advantage of Pydantic's 
# # validation and schema generation features and type adapters to generate 
# # the JSON schema directly from the function signature.
# def get_current_datetime(
#     date_format: Annotated[
#         str,
#         Field(
#             min_length=1,
#             description="A string specifying the format of the returned datetime. Uses Python's strftime format codes."
#         )
#     ] = "%Y-%m-%d %H:%M:%S"
# ) -> str:
#     """Returns the current date and time formatted according to the specified format."""
#     return datetime.now().strftime(date_format)

# # Generates the full JSON schema directly from the function!
# get_current_datetime_schema = TypeAdapter(get_current_datetime).json_schema()




# Map tool names to their Pydantic model and function
TOOL_REGISTRY = {
    "GetWeather": (GetWeather, get_weather),
    "GetTime": (GetTime, get_time),
    "GetCurrentDatetime": (GetCurrentDatetime, get_current_datetime),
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

