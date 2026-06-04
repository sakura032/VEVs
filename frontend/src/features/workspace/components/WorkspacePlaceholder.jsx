import Badge from "../../../shared/components/common/Badge";
import EmptyState from "../../../shared/components/common/EmptyState";
import LoadingState from "../../../shared/components/common/LoadingState";
import SectionCard from "../../../shared/components/common/SectionCard";
import PageHero from "../../../shared/components/layout/PageHero";
import { useProjectSnapshot } from "../hooks/useProjectSnapshot";

function formatInteger(value) {
  return typeof value === "number" ? value.toLocaleString("zh-CN") : "暂无";
}

function formatMetric(value) {
  return typeof value === "number" ? value.toFixed(3) : "暂无";
}

function formatBackendStatus(status) {
  if (!status || status === "offline") {
    return "离线";
  }
  if (status === "ready") {
    return "已就绪";
  }
  return status;
}

function formatReadyState(value) {
  return value ? "已就绪" : "待补充";
}

export default function WorkspacePlaceholder() {
  const { status, health, summary, error } = useProjectSnapshot();

  const jumpTo = (routeId) => {
    window.location.hash = routeId;
  };

  if (status === "loading") {
    return (
      <div className="app-shell">
        <LoadingState message="正在从后端读取项目摘要..." />
      </div>
    );
  }

  if (status === "error" || !summary) {
    return (
      <div className="app-shell">
        <EmptyState
          title="项目摘要暂不可用"
          message={
            error?.message ||
            "当前无法访问后端摘要接口，请先启动 Flask 服务后再刷新页面。"
          }
        />
      </div>
    );
  }

  const backendStatus = formatBackendStatus(health?.status ?? "offline");
  const lrSummary = summary.lr_gnn ?? {};
  const vesicleSummary = summary.vesicle ?? {};
  const pipeline = summary.pipeline ?? {};

  return (
    <div className="app-shell">
      <PageHero
        className="page-hero--workspace"
        eyebrow="项目总览"
        title="细胞外囊泡与 LR-GNN 一体化工作台"
        description="面向外泌体膜表面配体与靶细胞受体特异性结合研究的前期筛选、解释、预测与展示场景。"
        actions={
          <>
            <Badge label="后端状态" value={backendStatus} variant="success" />
            <Badge label="LR 边数" value={formatInteger(lrSummary.total_edges)} variant="info" />
            <Badge
              label="囊泡数据集"
              value={formatInteger(vesicleSummary.dataset_count)}
              variant="warning"
            />
          </>
        }
      />

      <main className="panel-stack">
        <section>
          <SectionCard>
            <div className="system-overview">
              <article className="system-overview__block">
                <h3 className="system-overview__title">系统背景</h3>
                <div className="panel-stack panel-stack--compact">
                  <p className="workspace-copy">
                    外泌体（exosome）膜表面配体与靶细胞受体之间的特异性结合，是外泌体靶向递送、
                    细胞摄取偏好和工程化改造设计的重要生物学基础。
                  </p>
                  <p className="workspace-copy">
                    肿瘤相关外泌体研究在真实湿实验中往往面临周期长、成本高、变量多、迭代慢等问题，
                    使候选设计筛选、靶向机制验证与方案优化都承受较高试错成本。
                  </p>
                </div>
              </article>

              <article className="system-overview__block">
                <h3 className="system-overview__title">系统作用</h3>
                <ul className="workspace-rules">
                  <li>通过构建虚拟囊泡模型，将外泌体膜表面配体、靶细胞受体与空间结构信息统一纳入可计算体系。</li>
                  <li>综合运用人工智能、图神经网络与结构可视化能力，加快候选互作筛选、预测评估与设计迭代。</li>
                  <li>推动形成干湿实验闭环，为药物递送优化、肿瘤靶向治疗与相关工程化研究提供辅助支撑。</li>
                </ul>
              </article>
            </div>
          </SectionCard>
        </section>

        <section className="showcase-snapshot-grid">
          <SectionCard
            title="工程链路状态"
            subtitle="用于确认数据处理、模型训练、接口服务与结构可视化是否已形成统一工作流。"
          >
            <ul className="workspace-rules">
              <li>原始配体-受体来源库：{formatReadyState(pipeline.raw_sources)}</li>
              <li>结构化处理表 `processed/v1`：{formatReadyState(pipeline.processed_tables)}</li>
              <li>图神经网络训练产物：{formatReadyState(pipeline.gnn_training)}</li>
              <li>囊泡三维可视化数据集：{formatReadyState(pipeline.vesicle_visualization)}</li>
            </ul>
          </SectionCard>

          <SectionCard
            title="核心规模指标"
            subtitle="以下指标反映当前 LR-GNN 数据规模与囊泡可视化资源的整体体量。"
          >
            <div className="lr-gnn-stats-grid">
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">配体节点</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatInteger(lrSummary.ligand_nodes)}
                </strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">受体节点</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatInteger(lrSummary.receptor_nodes)}
                </strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">最佳验证集 AUC</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatMetric(lrSummary.best_val_auc)}
                </strong>
              </article>
              <article className="lr-gnn-stat-tile">
                <span className="lr-gnn-stat-tile__label">囊泡数据集</span>
                <strong className="lr-gnn-stat-tile__value">
                  {formatInteger(vesicleSummary.dataset_count)}
                </strong>
              </article>
            </div>
          </SectionCard>
        </section>

        <section className="showcase-module-grid">
          <article className="showcase-module-card showcase-module-card--primary">
            <div className="showcase-module-card__header">
              <span className="showcase-module-card__eyebrow">主线分析</span>
              <div className="showcase-module-card__badges">
                <Badge label="核心能力" value="图训练与预测" variant="success" />
                <Badge label="分析对象" value="配体-受体互作" variant="info" />
              </div>
            </div>
            <h2 className="showcase-module-card__title">配体-受体智能分析</h2>
            <p className="showcase-module-card__description">
              该模块以配体-受体图神经网络为核心，串联原始数据整理、异构图构建、
              训练曲线评估与实时结合概率预测，是当前项目的主线分析能力。
            </p>
            <ul className="showcase-module-card__list">
              <li>支持交互式选择配体与受体，并向后端发起实时预测请求。</li>
              <li>展示验证集 AUC 与训练损失曲线，便于评估模型收敛质量。</li>
              <li>同步呈现节点数、边数和细胞受体映射规模等关键统计。</li>
            </ul>
            <div className="showcase-module-card__actions">
              <button
                type="button"
                className="control-button control-button--accent"
                onClick={() => jumpTo("lr-gnn-demo")}
              >
                进入 LR-GNN 分析
              </button>
            </div>
          </article>

          <article className="showcase-module-card showcase-module-card--secondary">
            <div className="showcase-module-card__header">
              <span className="showcase-module-card__eyebrow">三维结构</span>
              <div className="showcase-module-card__badges">
                <Badge label="核心能力" value="囊泡结构浏览" variant="warning" />
                <Badge label="分析层面" value="空间组分分布" variant="reserved" />
              </div>
            </div>
            <h2 className="showcase-module-card__title">全囊泡结构浏览</h2>
            <p className="showcase-module-card__description">
              该模块用于浏览粗粒化（coarse-grained, CG）囊泡模型，支持膜叶识别、
              组分筛选与剖切观察，可用于验证结构建模结果与空间分布特征。
            </p>
            <ul className="showcase-module-card__list">
              <li>支持在多个囊泡输出数据集之间切换并同步读取元数据。</li>
              <li>提供点云、局部球体、膜叶筛选与空间剖切等三维观察方式。</li>
              <li>与同一工程目录和后端数据源保持一致，不是孤立的展示页面。</li>
            </ul>
            <div className="showcase-module-card__actions">
              <button
                type="button"
                className="control-button control-button--secondary"
                onClick={() => jumpTo("whole-vesicle-explorer")}
              >
                打开结构浏览
              </button>
            </div>
          </article>
        </section>

      </main>
    </div>
  );
}
