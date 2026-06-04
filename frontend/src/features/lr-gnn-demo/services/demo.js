export function buildPairKey(ligandId, receptorId) {
  return `${ligandId}__${receptorId}`;
}

const TEXT_TRANSLATIONS = new Map([
  ["LR-GNN Training and Prediction Demo", "LR-GNN 训练与预测演示数据"],
  ["Raw LR sources", "原始 LR 来源库"],
  ["processed/v1 tables", "processed/v1 结构化表"],
  ["gnn_v1 node and edge tables", "gnn_v1 节点与边表"],
  ["heterograph checkpoint", "异构图模型检查点"],
  ["frontend-ready demo payload", "前端可直接消费的演示载荷"],
  [
    "Protein ligand example with strong curated evidence and a classic uptake receptor partner.",
    "蛋白类配体示例，具有较强人工整理证据，适合作为经典摄取受体配对案例。",
  ],
  [
    "Protein ligand with multiple lipid-transport-related receptors, useful for high-score comparison.",
    "蛋白类配体示例，可与多个脂质转运相关受体形成对照，适合比较高分组合。",
  ],
  [
    "Protein ligand from the semaphorin family, convenient for demonstrating receptor specificity.",
    "Semaphorin 家族蛋白配体，适合展示受体特异性识别特征。",
  ],
  [
    "Non-protein ligand example that proves the pipeline is not limited to protein-only LR pairs.",
    "非蛋白配体示例，用于说明当前流程并不局限于蛋白类配体-受体组合。",
  ],
  [
    "High-frequency uptake receptor often used as a positive comparison target.",
    "高频摄取受体，常作为阳性对照目标受体使用。",
  ],
  [
    "A classical lipid uptake receptor that pairs well with APOE for demonstration.",
    "经典脂质摄取受体，与 APOE 的配对具有较强示范意义。",
  ],
  [
    "Immune-related receptor that helps show cross-context protein pair scoring.",
    "免疫相关受体，可用于展示不同生物学背景下的蛋白配对评分。",
  ],
  [
    "Semaphorin co-receptor useful for a known-positive contrast with SEMA3F.",
    "Semaphorin 共受体，适合与 SEMA3F 构成已知阳性示例。",
  ],
  [
    "Semaphorin receptor that produces another recognizable known-positive pair.",
    "Semaphorin 受体，可形成另一组具有代表性的已知阳性配对。",
  ],
  [
    "A muscarinic receptor that provides an intuitive non-protein example with acetylcholine.",
    "毒蕈碱型受体，可与乙酰胆碱构成直观的非蛋白配体示例。",
  ],
  [
    "Known positive pair with curated evidence from ConnectomeDB and legacy labels.",
    "已知阳性配对，具有 ConnectomeDB 与人工整理标签的证据支持。",
  ],
  [
    "Known positive pair that is easy to explain as a lipid-transport-style interaction.",
    "已知阳性配对，可作为脂质转运相关互作的典型示例。",
  ],
  [
    "Known positive pair that adds an immune-receptor example to the showcase.",
    "已知阳性配对，可补充免疫受体相关示例。",
  ],
  [
    "Known positive pair that helps explain semaphorin receptor specificity.",
    "已知阳性配对，有助于解释 semaphorin 受体特异性。",
  ],
  [
    "Known positive pair that contrasts with the NRP1 example on the same ligand.",
    "已知阳性配对，可与同一配体对应的 NRP1 示例形成对照。",
  ],
  [
    "Known positive non-protein pair from CellPhoneDB, ideal for broadening the story beyond proteins.",
    "来自 CellPhoneDB 的已知非蛋白阳性配对，可扩展到蛋白之外的互作场景。",
  ],
  [
    "Known positive edge found in the curated LR table and available for model training.",
    "该配对属于已整理的阳性互作边，并已纳入模型训练。",
  ],
  [
    "Exploration pair outside the curated positive edge table, useful for contrast in the demo.",
    "该配对不在已整理的阳性互作边表中，可作为探索性对照组合。",
  ],
]);

function translateText(value) {
  if (typeof value !== "string") {
    return value;
  }
  return TEXT_TRANSLATIONS.get(value) ?? value;
}

export function normalizeLrGnnDemo(payload) {
  const ligands = Array.isArray(payload?.prediction_demo?.ligands)
    ? payload.prediction_demo.ligands.map((ligand) => ({
        ...ligand,
        story: translateText(ligand.story),
      }))
    : [];
  const receptors = Array.isArray(payload?.prediction_demo?.receptors)
    ? payload.prediction_demo.receptors.map((receptor) => ({
        ...receptor,
        story: translateText(receptor.story),
      }))
    : [];
  const pairs = Array.isArray(payload?.prediction_demo?.pairs)
    ? payload.prediction_demo.pairs.map((pair) => ({
        ...pair,
        note: translateText(pair.note),
      }))
    : [];
  const featuredPairs = Array.isArray(payload?.prediction_demo?.featured_pairs)
    ? payload.prediction_demo.featured_pairs.map((pair) => ({
        ...pair,
        note: translateText(pair.note),
      }))
    : [];
  const history = Array.isArray(payload?.training?.history) ? payload.training.history : [];
  const pipeline = Array.isArray(payload?.pipeline) ? payload.pipeline.map(translateText) : [];

  return {
    ...payload,
    meta: {
      ...(payload?.meta ?? {}),
      title: translateText(payload?.meta?.title),
    },
    pipeline,
    prediction_demo: {
      ...(payload?.prediction_demo ?? {}),
      ligands,
      receptors,
      pairs,
      featured_pairs: featuredPairs,
    },
    training: {
      ...(payload?.training ?? {}),
      history,
    },
  };
}

export function findDemoPair(demoPayload, ligandId, receptorId) {
  const pairs = demoPayload?.prediction_demo?.pairs ?? [];
  const pairKey = buildPairKey(ligandId, receptorId);
  return pairs.find((pair) => pair.pair_key === pairKey) ?? null;
}

export function scoreVariant(score, isKnownPair) {
  if (isKnownPair) {
    return "success";
  }
  if (typeof score === "number" && score >= 0.5) {
    return "warning";
  }
  return "info";
}
