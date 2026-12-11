from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors

from .schemas import AtomSchema, BondSchema, StructureResponse


def smiles_to_3d(smiles: str, name: str) -> StructureResponse:
    smiles = smiles.strip()

    if not smiles:
        raise ValueError("SMILES cannot be empty.")

    # Parse the SMILES into atoms and bonds.
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError("RDKit could not parse this SMILES string.")

    # Add hydrogens explicitly so they can also be rendered.
    mol = Chem.AddHs(mol)

    # Generate a 3D conformer.
    params = AllChem.ETKDGv3()
    params.randomSeed = 42

    result = AllChem.EmbedMolecule(mol, params)
    if result != 0:
        raise ValueError("RDKit could not generate 3D coordinates.")

    # Refine the geometry when a supported force field is available.
    optimization_method = "none"

    if AllChem.MMFFHasAllMoleculeParams(mol):
        try:
            AllChem.MMFFOptimizeMolecule(mol, maxIters=200)
            optimization_method = "MMFF"
        except Exception:
            pass

    if (
        optimization_method == "none"
        and AllChem.UFFHasAllMoleculeParams(mol)
    ):
        try:
            AllChem.UFFOptimizeMolecule(mol, maxIters=200)
            optimization_method = "UFF"
        except Exception:
            pass

    conformer = mol.GetConformer()

    atoms = []
    for atom in mol.GetAtoms():
        position = conformer.GetAtomPosition(atom.GetIdx())

        atoms.append(
            AtomSchema(
                id=atom.GetIdx(),
                element=atom.GetSymbol(),
                position=(
                    round(float(position.x), 4),
                    round(float(position.y), 4),
                    round(float(position.z), 4),
                ),
                formal_charge=atom.GetFormalCharge(),
                aromatic=atom.GetIsAromatic(),
            )
        )

    bonds = []
    for bond in mol.GetBonds():
        bonds.append(
            BondSchema(
                from_atom=bond.GetBeginAtomIdx(),
                to_atom=bond.GetEndAtomIdx(),
                order=float(bond.GetBondTypeAsDouble()),
                aromatic=bond.GetIsAromatic(),
            )
        )

    return StructureResponse(
        name=name,
        formula=rdMolDescriptors.CalcMolFormula(mol),
        optimization_method=optimization_method,
        atoms=atoms,
        bonds=bonds,
    )