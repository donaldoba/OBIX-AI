import json
from pathlib import Path

catalog = Path(__file__).with_name("prices.json")

def lookup_price(part):
    data = json.loads(catalog.read_text(encoding="utf-8"))
    for name, price in data.items():
        if name.lower() == part.strip().lower():
            return {"part": name, "price_fcfa": price}
    return {"part": part, "error": "Part not found"}


import re

PRICE = re.compile(r"\b(price|prices|costs?|pricing|how much|prix|combien|co[uû]te(?:nt)?|co[uû]t|tarif)\b", re.I)


def ask(question):
    question = " ".join(question.split())
    french = re.search(r"\b(bonjour|salut|bonsoir|prix|combien|co[uû]te|quel|quelle|est-ce)\b", question, re.I)
    clarify = ("Quel composant ? Par exemple, « Combien coûte le SG90 ? »" if french
               else "Which part? Try asking 'How much is an ESP32?'")
    if not PRICE.search(question):
        if french:
            print("Bonjour ! Je peux uniquement vérifier le prix d’un composant. Tapez parts pour voir la liste.")
        elif re.fullmatch(r"(hi|hello|hey)[ ,!]*(how are you)?[?.! ]*", question, re.I):
            print("Hi! Which part would you like a price for? Type parts to see the list.")
        else:
            print("I can only look up component prices. Try 'How much is an ESP32?' or type parts.")
        return None
    if re.fullmatch(r"(what is the price|what's the price|how much|how much is it|quel est le prix|combien ça coûte)[ ?.!]*", question, re.I):
        print(clarify)
        return None

    instructions = (
        'Extract one exact part name copied from the question. '
        'Return only JSON with keys "tool" and "part". '
        'Use "lookup_price" for tool. If no single part is named, return {}. '
        'No markdown or explanation.'
    )
    request = generate([{"role": "system", "content": instructions},
                        {"role": "user", "content": question}])
    print("1. Model request:", request)
    try:
        call = json.loads(request)
    except json.JSONDecodeError:
        raise ValueError("The model did not return JSON. Inspect line 1 and rephrase.") from None
    if call == {} or (isinstance(call, dict) and set(call) == {"tool", "part"}
                      and call["tool"] == "lookup_price" and isinstance(call["part"], str)
                      and not call["part"].strip()):
        print(clarify)
        return None
    if (not isinstance(call, dict) or set(call) != {"tool", "part"}
            or call["tool"] != "lookup_price" or not isinstance(call["part"], str)
            or not call["part"].strip()):
        raise ValueError("Invalid request. No function ran.")

    part = call["part"].strip()
    if not re.search(r"(?<![\w-])" + re.escape(part) + r"(?![\w-])", question, re.I):
        print("Please name one part exactly as it appears in the catalog. No lookup ran.")
        return None
    result = lookup_price(part)
    print("2. Python result:", result)
    answer = generate([
        {"role": "system", "content": "Answer in one sentence using only the sample tool result. "
         "Use FCFA. If there is an error say the part is missing. Never guess a price."},
        {"role": "user", "content": question + "\nTool result: " + json.dumps(result)}
    ])
    print("3. Model answer:", answer)
    return result


if __name__ == "__main__":
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    model_id = "Qwen/Qwen3-1.7B"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("Using", device)
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(
        model_id, torch_dtype=torch.float16 if device == "cuda" else torch.float32
    ).to(device).eval()
    print("Model ready")

    def generate(messages):
        prompt = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
        inputs = tokenizer(prompt, return_tensors="pt").to(device)
        with torch.inference_mode():
            output = model.generate(**inputs, max_new_tokens=100, do_sample=False,
                                    temperature=1.0, top_p=1.0, top_k=50)
        new_tokens = output[0, inputs["input_ids"].shape[1]:]
        return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

    print("Ask for one part price, or type parts or exit.")
    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        if question.lower() == "parts":
            print(", ".join(json.loads(catalog.read_text(encoding="utf-8"))))
            continue
        try:
            ask(question)
        except ValueError as error:
            print(error)
