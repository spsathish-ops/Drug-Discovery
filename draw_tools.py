import hashlib
import os

from rdkit import Chem
from rdkit.Chem import Draw


def draw_molecule(smiles: str) -> str:
    """Draw the 2D structure of a molecule from a SMILES string and save it as an image.

    Args:
        smiles: The SMILES string of the molecule.
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return "Invalid SMILES string."

    os.makedirs("images", exist_ok=True)
    name = hashlib.md5(smiles.encode()).hexdigest()[:8]
    path = f"images/mol_{name}.png"
    Draw.MolToImage(mol, size=(400, 400)).save(path)
    return f"Drawing saved: {path}"


if __name__ == "__main__":
    print(draw_molecule("COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1"))