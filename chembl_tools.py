from chembl_webresource_client.new_client import new_client


def find_egfr_inhibitors(max_ic50_nm: float = 10, limit: int = 5) -> str:
    """Find EGFR inhibitors in ChEMBL with an IC50 at or below a value in nM.

    Args:
        max_ic50_nm: Maximum IC50 in nanomolar, for example 10.
        limit: How many compounds to return.
    """
    try:
        max_ic50_nm = float(max_ic50_nm)
        limit = int(limit)
        query = new_client.activity.filter(
            target_chembl_id="CHEMBL203",
            standard_type="IC50",
            standard_units="nM",
            standard_relation="=",
            standard_value__lte=max_ic50_nm,
        ).only(
            ["molecule_chembl_id", "canonical_smiles", "standard_value"]
        )
        rows = list(query[:60])
    except Exception as e:
        return f"ChEMBL lookup failed: {e}"

    best = {}
    for r in rows:
        mol_id = r.get("molecule_chembl_id")
        smiles = r.get("canonical_smiles")
        try:
            value = float(r["standard_value"])
        except (KeyError, TypeError, ValueError):
            continue
        if mol_id and smiles and (mol_id not in best or value < best[mol_id][0]):
            best[mol_id] = (value, smiles)

    if not best:
        return "No compounds found."

    ranked = sorted(best.items(), key=lambda item: item[1][0])[:limit]
    lines = [
        f"{mol_id}: IC50 {value} nM, SMILES {smiles}"
        for mol_id, (value, smiles) in ranked
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print(find_egfr_inhibitors(10, 5))