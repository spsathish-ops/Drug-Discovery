import ollama
import streamlit as st

from chem_tools import check_lipinski
from chembl_tools import find_inhibitors
from draw_tools import draw_molecule

TOOLS = {
    "check_lipinski": check_lipinski,
    "find_inhibitors": find_inhibitors,
    "draw_molecule": draw_molecule,
}

try:
    from pubmed_tools import search_pubmed
    TOOLS["search_pubmed"] = search_pubmed
except ImportError:
    pass

MODEL = "qwen2.5:3b"
OPTIONS = {"temperature": 0, "num_ctx": 2048}

SYSTEM = (
    "You are Jarvis, an assistant for pharmacy and drug discovery. "
    "check_lipinski: use it whenever the user gives a SMILES string or "
    "asks about Lipinski, drug-likeness, molecular weight or logP. "
    "find_inhibitors: use it whenever the user asks to find or list "
    "inhibitors or potent compounds for a protein target. "
    "draw_molecule: use it whenever the user asks to draw or show a "
    "structure from a SMILES string. "
    "search_pubmed: use it whenever the user asks for papers or "
    "literature. Never invent SMILES strings, numbers or papers; only "
    "use SMILES that the user gave or that a tool returned. "
    "After using a tool, report only its results. "
    "Do not add extra opinions or claims beyond the tool output."
)

st.set_page_config(page_title="Jarvis", page_icon="🧪")
st.title("Jarvis: drug discovery assistant")
st.caption("Runs locally with an open-source model. Database lookups use the internet.")

if "history" not in st.session_state:
    st.session_state.history = [{"role": "system", "content": SYSTEM}]
    st.session_state.shown = []

for role, text, images in st.session_state.shown:
    with st.chat_message(role):
        st.markdown(text)
        for img in images:
            st.image(img, width=300)

prompt = st.chat_input("Ask Jarvis...")

if prompt:
    st.session_state.shown.append(("user", prompt, []))
    with st.chat_message("user"):
        st.markdown(prompt)

    history = st.session_state.history
    history.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Jarvis is thinking..."):
            reply = ollama.chat(
                model=MODEL,
                messages=history,
                tools=list(TOOLS.values()),
                options=OPTIONS,
            )
            msg = reply.message
            history.append(msg)

            used = []
            images = []
            if msg.tool_calls:
                for call in msg.tool_calls:
                    name = call.function.name
                    fn = TOOLS.get(name)
                    if fn:
                        try:
                            result = fn(**call.function.arguments)
                        except Exception as e:
                            result = f"Tool error: {e}"
                    else:
                        result = "Unknown tool."
                    used.append(name)
                    result = str(result)
                    if name == "draw_molecule" and result.startswith(
                        "Drawing saved: "
                    ):
                        images.append(result.split(": ", 1)[1])
                    history.append({
                        "role": "tool",
                        "content": result,
                        "tool_name": name,
                    })
                reply = ollama.chat(
                    model=MODEL,
                    messages=history,
                    options=OPTIONS,
                )
                msg = reply.message
                history.append(msg)

        answer = msg.content
        if used:
            answer = "*Tool used: " + ", ".join(used) + "*\n\n" + answer
        st.markdown(answer)
        for img in images:
            st.image(img, width=300)

    st.session_state.shown.append(("assistant", answer, images))