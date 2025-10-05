# text_rewriter.py
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load Granite model (only once)
print("⏳ Loading Granite model... this may take some time on first run.")
model_name = "ibm-granite/granite-3.3-2b-instruct"

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    low_cpu_mem_usage=True
).to("cuda" if torch.cuda.is_available() else "cpu")

def rewrite_text(input_text, tone="Neutral", max_new_tokens=256):
    """
    Rewrites the input text in a given tone using Granite 3.3 2B Instruct.
    tone options: Neutral, Suspenseful, Inspiring
    """
    prompt = f"Rewrite the following text in a {tone} tone:\n\n{input_text}\n\nRewritten:"
    
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024).to(model.device)
    
    outputs = model.generate(
        **inputs,
        max_new_tokens=max_new_tokens,
        do_sample=True,
        top_p=0.9,
        temperature=0.8
    )
    
    rewritten = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return rewritten
