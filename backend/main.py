from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .chemistry import smiles_to_3d
from .pubchem import (
    PubChemNoStructure,
    PubChemUnavailable,
    resolve_pubchem_name,
)
from .schemas import StructureResponse


app = FastAPI(title="Molecular 3D API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SmilesRequest(BaseModel):
    name: str = Field(default="Unknown compound", max_length=200)
    smiles: str = Field(min_length=1)


class NameRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)


@app.get("/api/health")
def health_check():
    return {"status": "online"}


@app.post("/api/structure/smiles", response_model=StructureResponse)
def create_structure_from_smiles(request: SmilesRequest):
    try:
        return smiles_to_3d(
            smiles=request.smiles,
            name=request.name.strip() or "Unknown compound",
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/api/structure/name", response_model=StructureResponse)
def create_structure_from_name(request: NameRequest):
    name = request.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Name cannot be empty.")

    # Ask PubChem to resolve the name and provide a SMILES.
    try:
        cid, smiles, pubchem_formula = resolve_pubchem_name(name)
    except PubChemNoStructure as error:
        # Gemini fallback will be added later.
        raise HTTPException(status_code=404, detail=str(error)) from error
    except PubChemUnavailable as error:
        raise HTTPException(status_code=502, detail=str(error)) from error

    # RDKit uses the SMILES to build the molecule and generate 3D coordinates.
    try:
        structure = smiles_to_3d(smiles=smiles, name=name)
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=f"PubChem found the compound, but RDKit could not build its 3D structure: {error}",
        ) from error

    # Check that PubChem's formula agrees with RDKit's parsed structure.
    if pubchem_formula and structure.formula != pubchem_formula:
        raise HTTPException(
            status_code=502,
            detail=(
                f"Formula mismatch: PubChem returned {pubchem_formula}, "
                f"but RDKit calculated {structure.formula}."
            ),
        )

    # These fields must exist in StructureResponse in schemas.py.
    structure.identity_source = "pubchem"
    structure.pubchem_cid = cid

    return structure