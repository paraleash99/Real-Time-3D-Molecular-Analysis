from urllib.parse import quote

import requests


BASE_URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"


class PubChemNoStructure(Exception):
    """PubChem did not return a usable record for this name."""


class PubChemUnavailable(Exception):
    """PubChem could not be reached or returned a service error."""


def _get_json(url: str, not_found_message: str) -> dict:
    try:
        response = requests.get(
            url,
            timeout=20,
            headers={"User-Agent": "Molecular3DViewer/0.1"},
        )
    except requests.RequestException as exc:
        raise PubChemUnavailable("Could not connect to PubChem.") from exc

    if response.status_code in (400, 404):
        raise PubChemNoStructure(not_found_message)

    if response.status_code != 200:
        raise PubChemUnavailable(
            f"PubChem returned HTTP {response.status_code}."
        )

    try:
        return response.json()
    except ValueError as exc:
        raise PubChemUnavailable("PubChem returned an unreadable response.") from exc


def resolve_pubchem_name(name: str) -> tuple[int, str, str | None]:
    """Return (PubChem CID, SMILES, formula) for a compound name."""

    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Compound name cannot be empty.")

    encoded_name = quote(clean_name, safe="")

    # First resolve the name to a PubChem compound ID.
    cid_url = f"{BASE_URL}/compound/name/{encoded_name}/cids/JSON"
    cid_data = _get_json(
        cid_url,
        f"PubChem found no compound matching '{clean_name}'.",
    )

    cids = cid_data.get("IdentifierList", {}).get("CID", [])
    if not cids:
        raise PubChemNoStructure(
            f"PubChem found no compound matching '{clean_name}'."
        )

    # Prototype behavior: use PubChem's first result.
    # Ambiguous names should eventually show candidates for the user to choose.
    cid = int(cids[0])

    # Get the structure's SMILES and formula.
    properties_url = (
        f"{BASE_URL}/compound/cid/{cid}/property/"
        "MolecularFormula,IsomericSMILES/JSON"
    )
    property_data = _get_json(
        properties_url,
        f"PubChem found CID {cid}, but no usable structure for '{clean_name}'.",
    )

    try:
        properties = property_data["PropertyTable"]["Properties"][0]
    except (KeyError, IndexError, TypeError) as exc:
        raise PubChemNoStructure(
            f"PubChem returned no usable structure for '{clean_name}'."
        ) from exc

    # PubChem responses can use different field names for SMILES.
    smiles = (
        properties.get("IsomericSMILES")
        or properties.get("SMILES")
        or properties.get("CanonicalSMILES")
        or properties.get("ConnectivitySMILES")
    )

    if not smiles:
        raise PubChemNoStructure(
            f"PubChem returned no usable SMILES for '{clean_name}'."
        )

    return cid, smiles, properties.get("MolecularFormula")