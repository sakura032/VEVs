"""面向特异性配体-受体结合建模的领域对象。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, kw_only=True)
class Ligand:
    """所有表面配体候选对象共享的基础类。"""

    ligand_id: str  
    name: str  
    group: str | None = None  # 可选的生物学或化学分组。
    #confidence: str | None = None  # 人工整理后的置信等级，例如 high/medium/low。
    source_db: str | None = None  # 产生该记录的数据库或文献来源。
    source_id: str | None = None  # 来源数据库中的原始标识符。
    pmid: str | None = None  # 支持该记录的 PubMed ID 或 PMID 列表。



@dataclass(frozen=True, kw_only=True)
class ProteinLigand(Ligand):
    """蛋白类配体，主要通过基因符号或通用蛋白 ID 标识。"""

    protein_id: str | None = None  
    gene_symbol: str | None = None  # 蛋白配体对应的基因符号。
    


@dataclass(frozen=True, kw_only=True)
class LipidLigand(Ligand):
    """暴露在囊泡表面的脂质类配体。"""

    lipidmaps_id: str | None = None  
    head_group: str | None = None  # 脂质头基类别，例如 PS 或 PC。
    #exposure: str | None = None  # 表面暴露状态，例如 outer 或 enriched。


@dataclass(frozen=True, kw_only=True)
class GlycanLigand(Ligand):
    """糖链类配体或糖链样表面识别基序。"""

    glytoucan_id: str | None = None  # 用于糖链检索的 GlyTouCan 标识符。
    glycan_class: str | None = None  # 糖链类别或表面识别基序分类。


@dataclass(frozen=True, kw_only=True)
class NonProteinLigand(Ligand):
    """暂未人工细分为脂质、糖链或小分子的非蛋白配体。"""

    raw_ligand_name: str | None = None  # 原始来源中的 ligand 名称。
    proxy_gene_symbol: str | None = None  # biosynthesis enzyme proxy gene。
    chebi_id: str | None = None  # 若有可用的 ChEBI 标识符。
    ligand_type_guess: str | None = None  # 来源提供的粗分类，例如 small_molecule。
    molecule_class: str | None = None  # 来源中的分子类别，例如 Steroids。


@dataclass(kw_only=True)
class Vesicle:
    """由一组表面配体组合而成的囊泡类型。"""

    vesicle_id: str  
    name: str  
    #source_cell_type_id: str | None = None  # 产生该囊泡的来源细胞类型标识符。
    #condition: str | None = None  # 生物学条件或实验条件。
    ligands: list[Ligand] = field(default_factory=list)  # 组合到该囊泡上的表面配体列表。

    def add_ligand(self, ligand: Ligand) -> None:
        self.ligands.append(ligand)


@dataclass(frozen=True, kw_only=True)
class Receptor:
    """靶细胞表面受体候选对象。"""

    receptor_id: str  # 受体在整理后 LR-GNN 数据表中的稳定标识符。
    gene_symbol: str  # 用于跨来源映射受体记录的基因符号。
    name: str | None = None  # 便于人工阅读的受体名称。
    #family: str | None = None  # 受体家族或功能类别。
    #confidence: str | None = None  # 人工整理后的受体注释置信等级。


@dataclass(kw_only=True)
class TargetCell:
    """带有受体谱的具体靶细胞类型。"""

    cell_type_id: str  
    name: str  # 靶细胞类型名称，例如 hepatocyte 或 Kupffer cell。
    major_class: str  # 用于组织靶向标签的上级细胞分类。
    organ_id: str  # 该靶细胞类型所在器官的标识符。
    receptors: list[Receptor] = field(default_factory=list)  # 该靶细胞类型的表面受体谱。

    def add_receptor(self, receptor: Receptor) -> None:
        self.receptors.append(receptor)


@dataclass(kw_only=True)
class Organ:
    """由具体靶细胞类型组成的器官上下文。"""

    organ_id: str  
    name: str  
    target_cells: list[TargetCell] = field(default_factory=list)  # 该器官中的具体靶细胞类型列表。

    def add_target_cell(self, target_cell: TargetCell) -> None:
        self.target_cells.append(target_cell)


__all__ = [
    "GlycanLigand",
    "Ligand",
    "LipidLigand",
    "NonProteinLigand",
    "Organ",
    "ProteinLigand",
    "Receptor",
    "TargetCell",
    "Vesicle",
]
