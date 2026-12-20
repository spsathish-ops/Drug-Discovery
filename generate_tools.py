import hashlib
import os
import random
from itertools import islice

from rdkit import Chem, DataStructs
from rdkit.Chem import BRICS, Crippen, Descriptors, Draw, Lipinski
from rdkit.Chem import rdFingerprintGenerator

GEFITINIB = "COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1"
ERLOTINIB = "COCCOc1cc2ncnc(Nc3cccc(C#C)c3)c2cc1OCCOC"

# Core shared by these EGFR drugs: 4-anilinoquinazoline
CORE = Chem.MolFromSmarts("c1ccccc1[NX3;H1]c1ncnc2ccccc12")
FP = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)


def _passes_lipinski(mol):
    violations = 0
    if Descriptors.MolWt(mol) > 500:
        violations += 1
    if Crippen.MolLogP(mol) > 5:
        violations += 1
    if Lipinski.NumHDonors(mol) > 5:
        violations += 1
    if Lipinski.NumHAcceptors(mol) > 10:
        violations += 1
    return violations <= 1


def generate_analogs(seed_smiles: str = GEFITINIB, n: int = 6) -> str:
    """Propose new EGFR-like molecules by recombining fragments of known EGFR drugs.

    Args:
        seed_smiles: SMILES of the molecule to stay similar to.
        n: How many proposed molecules to return.
    """
    seed = Chem.MolFromSmiles(seed_smiles)
    if seed is None:
        return "Invalid SMILES string."
    n = int(n)

    parents = [seed, Chem.MolFromSmiles(GEFITINIB), Chem.MolFromSmiles(ERLOTINIB)]
    known = {Chem.MolToSmiles(m) for m in parents}

    frags = set()
    for m in parents:
        frags.update(BRICS.BRICSDecompose(m))
    frag_mols = [Chem.MolFromSmiles(f) for f in sorted(frags)]
    frag_mols = [f for f in frag_mols if f is not None]

    random.seed(0)
    seed_fp = FP.GetFingerprint(seed)
    found = {}
    for m in islice(BRICS.BRICSBuild(frag_mols), 3000):
        try:
            Chem.SanitizeMol(m)
        except Exception:
            continue
        smi = Chem.MolToSmiles(m)
        if smi in known or smi in found:
            continue
        if not m.HasSubstructMatch(CORE):
            continue
        if not _passes_lipinski(m):
            continue
        found[smi] = DataStructs.TanimotoSimilarity(seed_fp, FP.GetFingerprint(m))

    if not found:
        return "No new molecules passed the filters."

    ranked = sorted(found.items(), key=lambda item: item[1], reverse=True)[:n]
    mols = [Chem.MolFromSmiles(smi) for smi, _ in ranked]

    lines = []
    for (smi, sim), mol in zip(ranked, mols):
        lines.append(
            f"{smi} | similarity {sim:.2f} | "
            f"MW {Descriptors.MolWt(mol):.1f} | logP {Crippen.MolLogP(mol):.2f}"
        )

    os.makedirs("images", exist_ok=True)
    name = hashlib.md5(seed_smiles.encode()).hexdigest()[:8]
    path = f"images/analogs_{name}.png"
    legends = [f"similarity {sim:.2f}" for _, sim in ranked]
    Draw.MolsToGridImage(
        mols, molsPerRow=3, subImgSize=(300, 300), legends=legends
    ).save(path)

    return (
        f"Found {len(found)} candidates, showing top {len(ranked)}:\n"
        + "\n".join(lines)
        + f"\nGrid saved: {path}"
    )


if __name__ == "__main__":
    print(generate_analogs(GEFITINIB, 6))