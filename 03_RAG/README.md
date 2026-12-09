# RAG for PDF
This is a project to read PDF files and answer questions from the contents of the PDF.

## Download and Install supporting models
I have 16 GB RAM and 4 GB video Graphics card RAM. I have picked qwen3.5:4b to use as the model.

| Ollama Tag | Model Size | Fits in 4 GB VRAM? | Best Use Case on Your Setup |
| --- | --- | --- | --- |
| `qwen3.5:4b` | ~2.4?3.4 GB | Yes (fast GPU speeds) | Best all-around pick. Handles text + page images with strong reasoning while staying on your GPU. |
| `qwen3:4b` | ~2.5 GB | Yes (fast GPU speeds) | Best for pure text RAG. Slightly lighter footprint if you extract PDF text first and want extra room for context chunks. |
| `qwen3.5:9b` / `qwen3:8b` | ~5.2?6.6 GB | Partial (spills to 16 GB RAM) | Higher accuracy, slower speed. Useful for dense, complex PDFs if you do not mind slower token generation. |

```
ollama pull qwen3.5:4b
```
**Practical Setup Tips for 4 GB VRAM RAG**

- **Keep context windows moderate:** Set your RAG chunk retrieval to around **4K?8K tokens** of context so the KV cache does not push the 4B model out of your 4 GB VRAM.

- **Use a lightweight embedding model:** Pair your generator with `nomic-embed-text` or `bge-m3` in Ollama so embedding your PDFs uses minimal memory alongside the LLM.

- **Extract text before feeding:** Even though `qwen3.5:4b` supports vision, parsing standard PDFs into clean Markdown/text first saves VRAM for longer answers. [[1](https://www.hostinger.com/tutorials/ollama-gpu-requirements/), [2](https://www.youtube.com/watch?v=Rb2ZpijrDhA&amp;t=245), [3](https://localllm.in/blog/ollama-vram-requirements-for-local-llms)]

```
ollama pull nomic-embed-text
```
Since I have an older model of qwen installed, I will remove that as well 

```
ollama rm qwen
```

?

## Bug Fixing
The likely issue is an **Ollama endpoint/request mismatch** in `app.py`:

- The code posts to `/api/embeddings` but sends an `input` field.

- The current Ollama [embedding API](https://docs.ollama.com/api/embed) uses `/api/embed` with `input` and returns `embeddings`.

- Your response, `{"embedding": []}`, doesn?t match either response shape that `get_embeddings` handles, so it raises the `ValueError`.

Check that the endpoint and request/response format agree. One quick check is to POST a small string to `http://localhost:11434/api/embed` using model `nomic-embed-text:latest`; you should get a non-empty `embeddings` value. Also confirm the model is available in your Ollama installation.

One related issue to watch after resolving this: `create_vector_db` currently calls `get_embeddings` separately for each chunk, and the code creates a FAISS index but doesn?t add the vectors to it. Those may cause the next problem when you query the index.

?

### I tested the end point on Powershell
$body = @{ model = "nomic-embed-text:latest" input = "hello world" } | ConvertTo-Json $response = Invoke-RestMethod -Uri "[http://localhost:11434/api/embed](http://localhost:11434/api/embed)" -Method Post -ContentType "application/json" -Body $body $response

I get the response and I checked it with

$response.embeddings[0].Count

The issue the way embeddings were called. I fixed the issue with the help of copilot debugging.

 Updated `app.py` to use Ollama?s `/api/embed` endpoint, validate its response, and add the returned vectors to the FAISS index. Search now limits results to the number of indexed chunks.

?

?