from rdkit import Chem
from rdkit.Chem import Descriptors, Crippen, Lipinski


def check_lipinski(smiles: str) -> str:
    """Check a molecule against Lipinski's rule of 5."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return "Invalid SMILES string."

    mw = Descriptors.MolWt(mol)
    logp = Crippen.MolLogP(mol)
    hbd = Lipinski.NumHDonors(mol)
    hba = Lipinski.NumHAcceptors(mol)

    violations = 0
    if mw > 500:
        violations += 1
    if logp > 5:
        violations += 1
    if hbd > 5:
        violations += 1
    if hba > 10:
        violations += 1

    verdict = "PASSES" if violations <= 1 else "FAILS"

    return (
        f"Molecular weight: {mw:.1f}\n"
        f"LogP: {logp:.2f}\n"
        f"H-bond donors: {hbd}\n"
        f"H-bond acceptors: {hba}\n"
        f"Violations: {violations}\n"
        f"Result: {verdict} Lipinski's rule of 5"
    )


if __name__ == "__main__":
    # Test with gefitinib, an EGFR inhibitor
    gefitinib = "COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1"
    print(check_lipinski(gefitinib))