# Stable Diffusion V0 Image Generator using LLaMA 3 for prompting

This program utilizes the OFA-Sys/small-stable-diffusion-v0 model to generate 
images from user text prompts. It downloads the model locally and runs inference 
on CUDA if available, with attention slicing enabled for optimized performance.
Usage: Run the script and enter a descriptive image prompt at the console.

Next Steps in Development:
1. Add error handling for failed downloads or GPU memory issues.
2. Implement support for batch generation (multiple images per run).
3. Create an optional text-to-text interface using the local LLaMA 3 model 
   to refine prompts before image generation, reducing the need for manual input.
4. Add UI options for selecting different output sizes and formats (e.g., PNG, JPEG).
5. Consider integrating a web server (e.g., Flask/FastAPI) for remote usage.
"""

