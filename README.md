# OBIX AI · Robotics component price lookup

**Donald OBA · NEXLEVR · Agentic AI Developer · Beginner Task 1**

Ask about one robotics component in English or French. OBIX uses Qwen3-1.7B and a single Python tool to retrieve sample prices from a local JSON catalog. All prices are fictional and expressed in West African CFA francs.

## Live Colab demo

In the recorded run, “Hello, how are you?” skipped the tool. “Hello, how much is an ESP32?” triggered a lookup and returned 5,000 FCFA. The French SG90 query returned 2,000 FCFA. A Raspberry Pi query returned a missing item without inventing a price.

![Colab session showing requests, Python results, model answers and chat commands](colab-demo.webp)

## Run in Colab

Upload [OBIX_AI.ipynb](OBIX_AI.ipynb) to [Google Colab](https://colab.research.google.com) and run cells in order. The notebook creates its own prices.json in the runtime. It downloads Qwen3-1.7B, which can take several minutes. A GPU is optional. Type parts to see the catalog and exit to stop.

To run the standalone script in a fresh Colab session, upload agent.py and prices.json together using the Files sidebar. Run these two lines in a code cell.

```python
%pip -q install "transformers>=4.51,<5"
%run agent.py
```

## How a request becomes an answer

1. Python checks for common price wording. A greeting receives a short help message. No model or tool runs for that turn.
2. For a price question, Qwen proposes a JSON call containing the tool name and part, or an empty object to ask for clarification.
3. Python checks the JSON structure, allowed function name and part. If the name is absent from the question, the program refuses the lookup.
4. lookup_price reads prices.json and returns a price or a missing-part error. It ignores capitalization.
5. The program sends the question and result back to Qwen. Compare the answer with the printed Python result to spot mistakes. Each turn ends here.

## What changed

In the first live trial, both greetings triggered a lookup for SG90, an example in the original prompt. The price was correct for SG90, but the user had never asked for it. The revised prompt removes that example and the program checks intent and part names before executing the tool.

Run `python -m unittest -v` in this directory for eleven offline tests using simulated model requests. These check the Python logic. To check the model in Colab, try the following inputs.

 Question | Expected behavior 
 Hello, how are you? | Help message and no tool call 
 What is the price? | Ask which part, no lookup 
 What is an ESP32? | Explain the price-only scope, no lookup 
 Hello, how much is an ESP32? | ESP32, 5000 FCFA 
 What is the price of Arduino Uno? | Arduino Uno, 7500 FCFA 
 Combien coûte le SG90 ? | SG90, 2000 FCFA 
 How much is a Raspberry Pi? | Missing, no invented price 
 Can you tell me the cost of an HC-SR04? | HC-SR04, 1500 FCFA 

The wording check can miss indirect questions. This version has no conversation memory, quantity calculations or reliable comparison of multiple items. The model may still misread a name or format a reply incorrectly.
