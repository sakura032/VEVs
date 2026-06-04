import { useEffect, useMemo, useState } from "react";

import EmptyState from "../../../shared/components/common/EmptyState";
import Badge from "../../../shared/components/common/Badge";
import LoadingState from "../../../shared/components/common/LoadingState";
import SectionCard from "../../../shared/components/common/SectionCard";
import PageHero from "../../../shared/components/layout/PageHero";
import { useLrGnnDemoData } from "../hooks/useLrGnnDemoData";
import { predictLrPair } from "../services/api";
import { findDemoPair, scoreVariant } from "../services/demo";
import LrGnnMiniChart from "./LrGnnMiniChart";

function formatMetric(value) {
  return typeof value === "number" ? value.toFixed(3) : "暂无";
}

function formatInteger(value) {
  return typeof value === "number" ? value.toLocaleString("zh-CN") : "暂无";
}

function formatPercent(value) {
  return typeof value === "number" ? `${(value * 100).toFixed(1)}%` : "暂无";
}

function formatLigandType(value) {
  if (value === "protein") {
    return "蛋白配体";
  }
  if (value === "non_protein") {
    return "非蛋白配体";
  }
  return value || "暂无";
}

function formatSplitLabel(value) {
  if (value === "train") {
    return "训练集";
  }
  if (value === "val") {
    return "验证集";
  }
  if (value === "test") {
    return "测试集";
  }
  return value;
}

export default function LrGnnDemoWorkspace() {
  const { status, demo, error } = useLrGnnDemoData();
  const [selectedLigandId, setSelectedLigandId] = useState("");
  const [selectedReceptorId, setSelectedReceptorId] = useState("");
  const [predictionState, setPredictionState] = useState({
    status: "idle",
    result: null,
    error: null,
  });

  useEffect(() => {
    if (!demo) {
      return;
    }
    const defaultPair = demo.prediction_demo?.default_pair ?? {};
    setSelectedLigandId(defaultPair.ligand_id ?? demo.prediction_demo.ligands[0]?.ligand_id ?? "");
    setSelectedReceptorId(
      defaultPair.receptor_id ?? demo.prediction_demo.receptors[0]?.receptor_id ?? "",
    );
  }, [demo]);

  const selectedPair = useMemo(
    () => findDemoPair(demo, selectedLigandId, selectedReceptorId),
    [demo, selectedLigandId, selectedReceptorId],
  );
  const selectedLigand = useMemo(
    () =>
      demo?.prediction_demo?.ligands?.find((ligand) => ligand.ligand_id === selectedLigandId) ?? null,
    [demo, selectedLigandId],
  );
  const selectedReceptor = useMemo(
    () =>
      demo?.prediction_demo?.receptors?.find(
        (receptor) => receptor.receptor_id === selectedReceptorId,
      ) ?? null,
    [demo, selectedReceptorId],
  );

  const valAucPoints = useMemo(
    () =>
      (demo?.training?.history ?? []).map((row) => ({
        epoch: row.epoch,
        value: row.val_auc,
      })),
    [demo],
  );
  const lossPoints = useMemo(
    () =>
      (demo?.training?.history ?? []).map((row) => ({
        epoch: row.epoch,
        value: row.loss,
      })),
    [demo],
  );

  useEffect(() => {
    if (!demo || !selectedLigandId || !selectedReceptorId) {
      return;
    }

    const ligand =
      demo.prediction_demo?.ligands?.find((entry) => entry.ligand_id === selectedLigandId) ?? null;
    const receptor =
      demo.prediction_demo?.receptors?.find((entry) => entry.receptor_id === selectedReceptorId) ?? null;

    let cancelled = false;
    setPredictionState({
      status: "loading",
      result: null,
      error: null,
    });

    predictLrPair({
      ligand_id: selectedLigandId,
      receptor_id: selectedReceptorId,
      ligand_gene_symbol: ligand?.gene_symbol ?? ligand?.label ?? "",
      receptor_gene_symbol: receptor?.gene_symbol ?? receptor?.label ?? "",
    })
      .then((result) => {
        if (cancelled) {
          return;
        }
        setPredictionState({
          status: "loaded",
          result,
          error: null,
        });
      })
      .catch((predictionError) => {
        if (cancelled) {
          return;
        }
        setPredictionState({
          status: "error",
          result: null,
          error: predictionError,
        });
      });

    return () => {
      cancelled = true;
    };
  }, [demo, selectedLigandId, selectedReceptorId]);

  if (status === "loading") {
    return (
      <div className="app-shell">
        <LoadingState message="正在加载 LR-GNN 演示数据..." />
      </div>
    );
  }

  if (status === "error" || !demo) {
    return (
      <div className="app-shell">
        <EmptyState
          title="LR-GNN 演示数据暂不可用"
          message={error?.message || "当前无法访问 LR-GNN 后端演示接口。"}
        />
      </div>
    );
  }

  const overview = demo.overview;
  const featuredPairs = demo.prediction_demo.featured_pairs ?? [];
  const bestMetrics = demo.training.best_checkpoint_metrics ?? {};
  const lastMetrics = demo.training.last_epoch_metrics ?? {};
  const liveScore = predictionState.result?.score;
  const liveKnownPair = selectedPair?.is_known_pair ?? false;
  const displayedScore = typeof liveScore === "number" ? liveScore : selectedPair?.score;
  const predictionSummary =
    predictionState.status === "loading"
      ? "页面正在向 Flask 后端请求最新预测结果。"
      : predictionState.status === "error"
        ? predictionState.error?.message || "实时预测失败，当前暂时回退为演示数据中的导出分数。"
        : predictionState.result
          ? `后端基于训练检查点返回的结合概率为 ${formatMetric(predictionState.result.score)}。`
          : "选择组合后，这里会显示实时预测反馈。";

  return (
    <div className="app-shell">
      <PageHero
        eyebrow="LR-GNN 主线分析"
        title="配体-受体图神经网络（LR-GNN）分析台"
        description="围绕外泌体膜表面配体与靶细胞受体互作预测，集中展示实时评分、训练质量核对、数据规模统计与候选示例对分析。"
        actions={
          <>
            <Badge label="最佳验证 AUC" value={formatMetric(overview.best_val_auc)} variant="success" />
            <Badge label="最佳测试 AUC" value={formatMetric(overview.best_test_auc)} variant="info" />
            <Badge label="最佳轮次" value={overview.best_epoch ?? "暂无"} variant="warning" />
          </>
        }
      />

      <main className="lr-gnn-dashboard">
        <div className="lr-gnn-dashboard__panel lr-gnn-dashboard__panel--predict">
          <SectionCard
            title="实时预测"
            subtitle="选择候选配体与受体后，系统会调用后端模型返回当前组合的特异性结合概率估计。"
          >
            <div className="panel-stack lr-gnn-predict-panel">
              <div className="lr-gnn-spotlight">
                <div className="lr-gnn-spotlight__main">
                  <span className="lr-gnn-spotlight__label">当前结合概率</span>
                  <strong className="lr-gnn-spotlight__value">
                    {predictionState.status === "loading" ? "计算中..." : formatMetric(displayedScore)}
                  </strong>
                </div>
                <div className="lr-gnn-spotlight__meta">
                  <Badge
                    label="互作状态"
                    value={liveKnownPair ? "已知阳性互作" : "待验证候选"}
                    variant={liveKnownPair ? "success" : "warning"}
                  />
                  <Badge
                    label="候选键"
                    value={selectedPair?.pair_key ?? "暂无"}
                    variant="reserved"
                  />
                </div>
              </div>

              <div className="control-row control-row--stacked">
                <label htmlFor="lr-gnn-ligand-select">配体示例</label>
                <select
                  id="lr-gnn-ligand-select"
                  className="control-select"
                  value={selectedLigandId}
                  onChange={(event) => setSelectedLigandId(event.target.value)}
                >
                  {demo.prediction_demo.ligands.map((ligand) => (
                    <option key={ligand.ligand_id} value={ligand.ligand_id}>
                      {ligand.label}（{formatLigandType(ligand.ligand_type)}）
                    </option>
                  ))}
                </select>
              </div>

              <div className="control-row control-row--stacked">
                <label htmlFor="lr-gnn-receptor-select">受体示例</label>
                <select
                  id="lr-gnn-receptor-select"
                  className="control-select"
                  value={selectedReceptorId}
                  onChange={(event) => setSelectedReceptorId(event.target.value)}
                >
                  {demo.prediction_demo.receptors.map((receptor) => (
                    <option key={receptor.receptor_id} value={receptor.receptor_id}>
                      {receptor.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="lr-gnn-badge-row lr-gnn-badge-row--insight">
                <Badge
                  label="得分等级"
                  value={liveKnownPair ? "已知参考" : "待进一步验证"}
                  variant={scoreVariant(displayedScore, liveKnownPair)}
                />
                <Badge
                  label="受体基因"
                  value={selectedReceptor?.gene_symbol || "暂无"}
                  variant="info"
                />
              </div>

              <div className="lr-gnn-annotation-card">
                <p className="workspace-copy">{selectedPair?.note ?? "请选择一个配体-受体组合以查看说明。"}</p>
                <p className="workspace-copy">{predictionSummary}</p>
              </div>
            </div>
          </SectionCard>
        </div>

        <div className="lr-gnn-dashboard__panel lr-gnn-dashboard__panel--charts">
          <SectionCard
            title="训练曲线"
            subtitle="用于核对模型训练是否稳定收敛，并快速识别验证性能与损失变化趋势。"
          >
            <div className="lr-gnn-chart-grid">
              <LrGnnMiniChart
                title="验证集 AUC"
                subtitle="数值越高代表模型对阳性与阴性互作的区分能力越强。"
                points={valAucPoints}
                stroke="var(--accent-blue)"
                valueFormatter={formatMetric}
              />
              <LrGnnMiniChart
                title="训练损失"
                subtitle="数值越低通常表示优化过程更稳定，可辅助判断训练是否有效。"
                points={lossPoints}
                stroke="var(--accent-cyan)"
                valueFormatter={formatMetric}
              />
            </div>
          </SectionCard>
        </div>

        <div className="lr-gnn-dashboard__panel lr-gnn-dashboard__panel--context">
          <SectionCard
            title="当前组合释义"
            subtitle="用于快速理解当前候选配体与受体的生物学含义、来源与互作上下文。"
          >
            <div className="lr-gnn-context-grid">
              <div className="lr-gnn-context-card">
                <h3 className="lr-gnn-context-card__title">配体</h3>
                <p className="lr-gnn-context-card__name">{selectedLigand?.label ?? "暂无"}</p>
                <p className="workspace-copy">{selectedLigand?.story ?? "暂无配体说明。"}</p>
                <ul className="lr-gnn-meta-list">
                  <li>类型：{formatLigandType(selectedLigand?.ligand_type)}</li>
                  <li>来源库：{selectedLigand?.source_db || "暂无"}</li>
                  <li>PMID 数量：{selectedLigand?.pmid_count ?? "暂无"}</li>
                </ul>
              </div>

              <div className="lr-gnn-context-card">
                <h3 className="lr-gnn-context-card__title">受体</h3>
                <p className="lr-gnn-context-card__name">{selectedReceptor?.label ?? "暂无"}</p>
                <p className="workspace-copy">{selectedReceptor?.story ?? "暂无受体说明。"}</p>
                <ul className="lr-gnn-meta-list">
                  <li>基因符号：{selectedReceptor?.gene_symbol || "暂无"}</li>
                  <li>配对键：{selectedPair?.pair_key ?? "暂无"}</li>
                  <li>结合概率：{formatPercent(displayedScore)}</li>
                </ul>
              </div>
            </div>
          </SectionCard>
        </div>

        <div className="lr-gnn-dashboard__panel lr-gnn-dashboard__panel--metrics">
          <SectionCard
            title="检查点指标"
            subtitle="对比最佳检查点与最后轮次的关键指标，便于判断模型保留策略是否合理。"
          >
            <div className="lr-gnn-metrics-grid">
              {["train", "val", "test"].map((split) => (
                <article key={split} className="lr-gnn-metric-card">
                  <h3 className="lr-gnn-metric-card__title">{formatSplitLabel(split)}</h3>
                  <p className="lr-gnn-metric-card__copy">
                    最佳检查点 AUC {formatMetric(bestMetrics?.[split]?.auc)} / AP{" "}
                    {formatMetric(bestMetrics?.[split]?.ap)}
                  </p>
                  <p className="lr-gnn-metric-card__copy">
                    最后轮次 AUC {formatMetric(lastMetrics?.[split]?.auc)} / AP{" "}
                    {formatMetric(lastMetrics?.[split]?.ap)}
                  </p>
                </article>
              ))}
            </div>
          </SectionCard>
        </div>

        <div className="lr-gnn-dashboard__panel lr-gnn-dashboard__panel--stats">
          <SectionCard
            title="数据规模"
            subtitle="这些统计值反映当前模型所依赖的结构化配体-受体知识图谱规模。"
          >
            <div className="lr-gnn-stats-grid">
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">配体节点</span>
                <strong className="lr-gnn-stat-tile__value">{formatInteger(overview.ligand_nodes)}</strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">受体节点</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatInteger(overview.receptor_nodes)}
                </strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">LR 总边数</span>
                <strong className="lr-gnn-stat-tile__value">{formatInteger(overview.total_edges)}</strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">蛋白配体边</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatInteger(overview.protein_edges)}
                </strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">非蛋白配体边</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatInteger(overview.non_protein_edges)}
                </strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">细胞受体映射</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatInteger(overview.cell_receptors)} 条，覆盖 {formatInteger(overview.cell_types)} 类细胞
                </strong>
              </article>
            </div>
          </SectionCard>
        </div>

        <div className="lr-gnn-dashboard__panel lr-gnn-dashboard__panel--pairs">
          <SectionCard
            title="典型示例对"
            subtitle="汇总代表性候选配体-受体组合，便于快速查看模型对不同生物学场景的响应。"
          >
            <div className="lr-gnn-pair-list">
              {featuredPairs.map((pair) => (
                <button
                  key={pair.pair_key}
                  type="button"
                  className={`lr-gnn-pair-row ${
                    pair.pair_key === selectedPair?.pair_key ? "is-active" : ""
                  }`}
                  onClick={() => {
                    setSelectedLigandId(pair.ligand_id);
                    setSelectedReceptorId(pair.receptor_id);
                  }}
                >
                  <div className="lr-gnn-pair-row__copy">
                    <strong>
                      {pair.ligand_label} → {pair.receptor_label}
                    </strong>
                    <span>{pair.note}</span>
                  </div>
                  <div className="lr-gnn-pair-row__meta">
                    <Badge
                      label="得分"
                      value={formatMetric(pair.score)}
                      variant={scoreVariant(pair.score, pair.is_known_pair)}
                    />
                  </div>
                </button>
              ))}
            </div>
          </SectionCard>
        </div>
      </main>
    </div>
  );
}
