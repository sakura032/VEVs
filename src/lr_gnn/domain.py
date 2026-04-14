"""Domain objects for ligand-receptor binding prediction."""

from __future__ import annotations

from dataclasses import dataclass, field


ROLE_LIGAND = 0
ROLE_RECEPTOR = 1


@dataclass(frozen=True)
class Protein:
    """A protein node identified by gene symbol."""

    gene_symbol: str
    role: int | None = None


@dataclass(frozen=True)
class Ligand(Protein):
    """A ligand protein on a vesicle surface."""

    role: int | None = ROLE_LIGAND


@dataclass(frozen=True)
class Receptor(Protein):
    """A receptor protein on a target cell membrane."""

    role: int | None = ROLE_RECEPTOR


@dataclass
class Vesicle:
    """A vesicle carrying ligand proteins."""

    vesicle_id: str
    ligands: list[Ligand] = field(default_factory=list)

    def add_ligand(self, ligand: Ligand) -> None:
        self.ligands.append(ligand)


@dataclass
class TargetCell:
    """A target cell carrying receptor proteins."""

    cell_id: str
    receptors: list[Receptor] = field(default_factory=list)

    def add_receptor(self, receptor: Receptor) -> None:
        self.receptors.append(receptor)
