# Jarvis: a local, open-source drug discovery assistant
![Jarvis web interface](screenshot.png)
A chat assistant that runs fully on your own computer using an open-source
model (via Ollama) and calls cheminformatics tools (RDKit).

![Jarvis web interface](screenshot.png)

## Features
- Local chat with an open-source LLM, no API key or cost
- Tool calling with RDKit and ChEMBL:
  - Lipinski rule-of-5 check for any SMILES string
  - Find potent inhibitors (by IC50) for any human protein target
  - Draw molecule structures
- Streamlit web interface
- Propose new EGFR - like molecules by fragment recombination

## Setup
1. Install [Ollama](https://ollama.com) and run `ollama pull qwen2.5:3b`
2. `pip install -r requirements.txt`
3. `python -m streamlit run app.py`

## Example
```
You: Is this EGFR inhibitor drug-like? COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1
```

## Roadmap
- ChEMBL bioactivity lookup (EGFR inhibitors)
- PubMed paper search
- Simple web interface

## Limitations
- Jarvis uses a small 3B-parameter local model, which can make mistakes
  when choosing tools or explaining results. The numbers from the tools
  (RDKit, ChEMBL) are the reliable part.
- Passing Lipinski's rule of 5 does not mean a compound is a good drug.
- The ChEMBL lookup samples a limited number of records and picks the
  first matching human protein target, so check the target name shown.

## License
MIT