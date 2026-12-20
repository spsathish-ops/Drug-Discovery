# Jarvis: a local, open-source drug discovery assistant
![Jarvis web interface](screenshot.png)
A chat assistant that runs fully on your own computer using an open-source
model (via Ollama) and calls cheminformatics tools (RDKit).

## Features
- Local chat with an open-source LLM, no API key or cost
- Tool calling: checks Lipinski's rule of 5 for any SMILES string

## Setup
1. Install [Ollama](https://ollama.com) and run `ollama pull qwen2.5:3b`
2. `pip install -r requirements.txt`
3. Web interface: `python -m streamlit run app.py`
4. Or terminal version: `python jarvis.py`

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
  when explaining results. The numbers from the tools (RDKit, ChEMBL)
  are the reliable part.
- Passing Lipinski's rule of 5 does not mean a compound is a good drug.
- The ChEMBL lookup samples a limited number of records, so it is not
  an exhaustive search.

## License
MIT