import SectionCard from "../../../shared/components/common/SectionCard";

export default function VesicleExplorerSidebar({
  datasets,
  selectedDataset,
  selectedDatasetId,
  setSelectedDatasetId,
  structure,
  representationMode,
  setRepresentationMode,
  displayMode,
  setDisplayMode,
  onResetCamera,
  renderPayload,
  residueOptions,
  residueFilter,
  setResidueFilter,
  leafletFilter,
  setLeafletFilter,
  clipAxis,
  setClipAxis,
  clipSide,
  setClipSide,
  clipFraction,
  setClipFraction,
  clipBounds,
  clipThresholdLabel,
  formatCount,
}) {
  return (
    <div className="panel-stack">
      <SectionCard
        title="数据源"
        subtitle="确认当前囊泡结构数据集已经纳入同一工程目录，并可被前端直接读取。"
      >
        <div className="panel-stack">
          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-dataset-select">数据集</label>
            <select
              id="vesicle-dataset-select"
              className="control-select"
              value={selectedDatasetId ?? ""}
              onChange={(event) => setSelectedDatasetId(event.target.value)}
              disabled={datasets.length === 0}
            >
              {datasets.map((dataset) => (
                <option key={dataset.dataset_id} value={dataset.dataset_id}>
                  {dataset.label ?? dataset.dataset_id}
                </option>
              ))}
            </select>
          </div>
          <div className="mono-text vesicle-source-path">
            {selectedDataset?.structure_url ?? "/api/vesicle/datasets"}
          </div>
          {selectedDataset?.label ? (
            <div className="vesicle-helper-note">
              当前展示: {selectedDataset.label}
            </div>
          ) : null}
          {selectedDataset?.updated_at ? (
            <div className="mono-text vesicle-meta-line">
              更新时间 = {selectedDataset.updated_at}
            </div>
          ) : null}
          {structure?.box ? (
            <div className="mono-text vesicle-meta-line">
              模拟盒 = {structure.box.x.toFixed(2)} × {structure.box.y.toFixed(2)} ×{" "}
              {structure.box.z.toFixed(2)} nm
            </div>
          ) : null}
        </div>
      </SectionCard>

      <SectionCard
        title="显示方式"
        subtitle="支持在总览与全珠子两种结构视图之间切换，并可重置观察相机。"
      >
        <div className="panel-stack">
          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-representation-mode">结构表示</label>
            <select
              id="vesicle-representation-mode"
              className="control-select"
              value={representationMode}
              onChange={(event) => setRepresentationMode(event.target.value)}
            >
              <option value="overview">囊泡总览</option>
              <option value="all-beads">全珠子结构</option>
            </select>
          </div>
          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-display-mode">渲染模式</label>
            <select
              id="vesicle-display-mode"
              className="control-select"
              value={displayMode}
              onChange={(event) => setDisplayMode(event.target.value)}
            >
              <option value="points">点云</option>
              <option value="spheres">局部球体</option>
            </select>
          </div>
          <button type="button" className="control-button" onClick={onResetCamera}>
            重置相机
          </button>
          {renderPayload?.note ? (
            <p className="vesicle-helper-note">{renderPayload.note}</p>
          ) : null}
        </div>
      </SectionCard>

      <SectionCard
        title="筛选条件"
        subtitle="可按组分类型或膜叶位置过滤结构，聚焦特定分子群体。"
      >
        <div className="panel-stack">
          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-residue-filter">组分类型</label>
            <select
              id="vesicle-residue-filter"
              className="control-select"
              value={residueFilter}
              onChange={(event) => setResidueFilter(event.target.value)}
            >
              {residueOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-leaflet-filter">膜叶</label>
            <select
              id="vesicle-leaflet-filter"
              className="control-select"
              value={leafletFilter}
              onChange={(event) => setLeafletFilter(event.target.value)}
            >
              <option value="all">全部</option>
              <option value="outer">外叶</option>
              <option value="inner">内叶</option>
              <option value="protein">蛋白</option>
            </select>
          </div>
        </div>
      </SectionCard>

      <SectionCard
        title="剖切视图"
        subtitle="可沿指定坐标轴进行空间剖切，用于观察囊泡内部结构。"
      >
        <div className="panel-stack">
          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-clip-axis">坐标轴</label>
            <select
              id="vesicle-clip-axis"
              className="control-select"
              value={clipAxis}
              onChange={(event) => setClipAxis(event.target.value)}
            >
              <option value="none">不启用</option>
              <option value="x">x</option>
              <option value="y">y</option>
              <option value="z">z</option>
            </select>
          </div>

          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-clip-side">保留区域</label>
            <select
              id="vesicle-clip-side"
              className="control-select"
              value={clipSide}
              onChange={(event) => setClipSide(event.target.value)}
              disabled={clipAxis === "none"}
            >
              <option value="positive">正向半空间</option>
              <option value="negative">负向半空间</option>
            </select>
          </div>

          <div className="control-row control-row--stacked">
            <label htmlFor="vesicle-clip-slider">阈值（{clipThresholdLabel}）</label>
            <input
              id="vesicle-clip-slider"
              className="vesicle-slider"
              type="range"
              min="0"
              max="100"
              step="1"
              value={Math.round(clipFraction * 100)}
              onChange={(event) =>
                setClipFraction(Number.parseInt(event.target.value, 10) / 100)
              }
              disabled={clipAxis === "none" || !clipBounds}
            />
          </div>
        </div>
      </SectionCard>

      <SectionCard
        title="组分统计"
        subtitle="统计当前结构文件中各类蛋白与脂质分子的数量与珠子规模。"
      >
        {structure ? (
          <ul className="vesicle-stats-list">
            {structure.residueCatalog.map((entry) => (
              <li key={entry.name} className="vesicle-stats-item">
                <span className="mono-text">{entry.name}</span>
                <span>
                  {formatCount(entry.moleculeCount)} 个分子 / {formatCount(entry.beadCount)} 个珠子
                </span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="vesicle-helper-note">加载结构数据后可查看组分统计信息。</p>
        )}
      </SectionCard>

      <SectionCard
        title="膜叶统计"
        subtitle="该统计说明当前结构不仅被渲染出来，而且已经完成膜叶识别与分类。"
      >
        {structure ? (
          <ul className="vesicle-stats-list">
            <li className="vesicle-stats-item">
              <span>外叶</span>
              <span>{formatCount(structure.leafletCounts.molecules.outer)} 个分子</span>
            </li>
            <li className="vesicle-stats-item">
              <span>内叶</span>
              <span>{formatCount(structure.leafletCounts.molecules.inner)} 个分子</span>
            </li>
            <li className="vesicle-stats-item">
              <span>蛋白</span>
              <span>{formatCount(structure.leafletCounts.molecules.protein)} 个分子</span>
            </li>
          </ul>
        ) : (
          <p className="vesicle-helper-note">
            载入结构数据后即可查看膜叶分类结果。
          </p>
        )}
      </SectionCard>
    </div>
  );
}
