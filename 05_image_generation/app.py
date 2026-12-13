from diffusers import StableDiffusionPipeline
from huggingface_hub import snapshot_download
import torch

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL = "llama3"


model_path = snapshot_download(
    repo_id = "OFA-Sys/small-stable-diffusion-v0",
    local_dir = "C:\\Dev\\AI\\tenaiprojects\\05_image_generation\\MODEL",
    local_dir_use_symlinks = False
)

# Execute the code up to here, to download the model to the local path.

# Generate image
pipe = StableDiffusionPipeline.from_pretrained(
    model_path,
    torch_dtype = torch.float32
)

pipe.to("cuda")
pipe.enable_attention_slicing()

prompt = input("Enter the image prompt: ")
image = pipe(prompt).images[0]
image.save("sample2.png")