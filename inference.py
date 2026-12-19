"""
KrishiMitra inference script.

Loads the Gemma base model plus the KrishiMitra LoRA adapter trained with
Adaption AutoScientist, then answers a farmer's question in English, Hindi
or Odia.

Usage:
    pip install -r requirements.txt
    python inference.py --adapter <hf-username>/krishimitra-gemma3-4b-lora \
        --question "Mere dhaan ke patte bhure ho rahe hain, kya karun?"
"""
import argparse

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE_MODEL = "google/gemma-3-4b-it"


def load(adapter: str, base: str = BASE_MODEL):
    tokenizer = AutoTokenizer.from_pretrained(base)
    model = AutoModelForCausalLM.from_pretrained(
        base,
        torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
        device_map="auto",
    )
    model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    return tokenizer, model


def ask(tokenizer, model, question: str, max_new_tokens: int = 512) -> str:
    messages = [{"role": "user", "content": question}]
    inputs = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True, return_tensors="pt"
    ).to(model.device)
    with torch.no_grad():
        out = model.generate(
            inputs,
            max_new_tokens=max_new_tokens,
            do_sample=True,
            temperature=0.4,
            top_p=0.9,
        )
    return tokenizer.decode(out[0][inputs.shape[-1]:], skip_special_tokens=True).strip()


def main():
    p = argparse.ArgumentParser(description="Ask KrishiMitra a farming question")
    p.add_argument("--adapter", required=True, help="HF repo id or local path of the LoRA adapter")
    p.add_argument("--base", default=BASE_MODEL)
    p.add_argument("--question", help="Question in English, Hindi or Odia; omit for interactive mode")
    args = p.parse_args()

    tokenizer, model = load(args.adapter, args.base)
    if args.question:
        print(ask(tokenizer, model, args.question))
        return

    print("KrishiMitra ready. Ask in English, Hindi or Odia (Ctrl+C to quit).")
    while True:
        try:
            q = input("\nFarmer: ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if q:
            print("\nKrishiMitra:", ask(tokenizer, model, q))


if __name__ == "__main__":
    main()
