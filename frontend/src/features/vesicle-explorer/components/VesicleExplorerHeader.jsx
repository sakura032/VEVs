import Badge from "../../../shared/components/common/Badge";

export default function VesicleExplorerHeader({
  selectedDataset,
  structure,
  renderPayload,
  representationMode,
  formatCount,
}) {
  const datasetLabel = selectedDataset?.label ?? selectedDataset?.dataset_id ?? "加载中";

  return (
    <header className="top-header">
      <div>
        <h1 className="top-header__title">全囊泡三维结构浏览器</h1>
        <p className="top-header__subtitle">
          该页面用于浏览粗粒化（coarse-grained, CG）囊泡模型，支持组分筛选、
          膜叶识别与空间剖切，可用于观察整体结构与局部空间分布。
        </p>
      </div>
      <div className="top-header__badges">
        <Badge label="当前成果" value={datasetLabel} variant="info" />
        <Badge
          label="珠子数"
          value={structure ? formatCount(structure.atomCount) : "加载中"}
          variant="success"
        />
        <Badge
          label={representationMode === "overview" ? "总览标记" : "可见珠子"}
          value={renderPayload ? formatCount(renderPayload.count) : "暂无"}
          variant="warning"
        />
      </div>
    </header>
  );
}
