from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class AtomSchema(BaseModel):
    id: int
    element: str
    position: tuple[float, float, float]
    formal_charge: int = 0
    aromatic: bool = False


class BondSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    # Python can't use "from" as a field name, so we give it a JSON alias.
    from_atom: int = Field(alias="from")
    to_atom: int = Field(alias="to")
    order: float
    aromatic: bool = False


class StructureResponse(BaseModel):
    status: Literal["success"] = "success"
    name: str
    formula: str
    representation_type: Literal["small_molecule"] = "small_molecule"
    coordinate_unit: Literal["angstrom"] = "angstrom"
    source: Literal["rdkit_computed"] = "rdkit_computed"
    optimization_method: str
    atoms: list[AtomSchema]
    bonds: list[BondSchema]
    identity_source: str = "user_supplied"
    pubchem_cid: Optional[int] = None