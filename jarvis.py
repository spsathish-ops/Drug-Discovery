import ollama
from chem_tools import check_lipinski

MODEL = "qwen2.5:3b"

SYSTEM = (
    "You are Jarvis, an assistant for pharmacy and drug discovery. "
    "You have a tool called check_lipinski. Whenever the user message "
    "contains a SMILES string or asks about Lipinski, drug-likeness, "
    "molecular weight or logP, you MUST call check_lipinski with the "
    "SMILES. Never guess these numbers yourself. "
    "After using a tool, report only its results and the verdict. "
    "Do not add extra opinions or claims beyond the tool output."
)

TOOLS = {"check_lipinski": check_lipinski}

history = [{"role": "system", "content": SYSTEM}]

print("Jarvis online. Type 'quit' to exit.")

while True:
    user = input("\nYou: ")
    if user.lower() == "quit":
        break

    history.append({"role": "user", "content": user})

    reply = ollama.chat(
        model=MODEL,
        messages=history,
        tools=list(TOOLS.values()),
        options={"temperature": 0},
    )
    msg = reply.message
    history.append(msg)

    if msg.tool_calls:
        for call in msg.tool_calls:
            print("[Jarvis is using tool:", call.function.name, "]")
            fn = TOOLS.get(call.function.name)
            if fn:
                result = fn(**call.function.arguments)
            else:
                result = "Unknown tool."
            history.append({
                "role": "tool",
                "content": str(result),
                "tool_name": call.function.name,
            })
        reply = ollama.chat(model=MODEL, messages=history)
        msg = reply.message
        history.append(msg)

    print("\nJarvis:", msg.content)