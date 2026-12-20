from chembl_webresource_client.new_client import new_client


def _find_target(name):
    hits = list(new_client.target.search(name)[:20])
    for t in hits:
        if (
            t.get("organism") == "Homo sapiens"
            and t.get("target_type") == "SINGLE PROTEIN"
        ):
            return t["target_chembl_id"], t.get("pref_name", name)
    return None, None


def find_inhibitors(
    target_name: str, max_ic50_nm: float = 10, limit: int = 5
) -> str:
    """Find compounds in ChEMBL with a low IC50 against a human protein target.

    Args:
        target_name: Gene or protein name, for example EGFR or BRAF.
        max_ic50_nm: Maximum IC50 in nanomolar, for example 10.
        limit: How many compounds to return.
    """
    try:
        max_ic50_nm = float(max_ic50_nm)
        limit = int(limit)
        target_id, label = _find_target(target_name)
        if not target_id:
            return f"No human protein target found for '{target_name}'."
        query = new_client.activity.filter(
            target_chembl_id=target_id,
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
        return f"Target: {label} ({target_id}). No compounds found."

    ranked = sorted(best.items(), key=lambda item: item[1][0])[:limit]
    lines = [
        f"{mol_id}: IC50 {value} nM, SMILES {smiles}"
        for mol_id, (value, smiles) in ranked
    ]
    return f"Target: {label} ({target_id})\n" + "\n".join(lines)


if __name__ == "__main__":
    print(find_inhibitors("EGFR", 10, 3))
    print()
    print(find_inhibitors("BRAF", 10, 3))