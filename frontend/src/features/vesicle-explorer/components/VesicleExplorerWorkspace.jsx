import { useEffect, useMemo, useState } from "react";

import EmptyState from "../../../shared/components/common/EmptyState";
import LoadingState from "../../../shared/components/common/LoadingState";
import { buildResidueFilterOptions, buildFilteredRenderPayload, formatCount } from "../utils/renderPayload";
import { useVesicleCatalog } from "../hooks/useVesicleCatalog";
import { useVesicleStructure } from "../hooks/useVesicleStructure";
import VesicleExplorerCanvas from "./VesicleExplorerCanvas";
import VesicleExplorerHeader from "./VesicleExplorerHeader";
import VesicleExplorerSidebar from "./VesicleExplorerSidebar";

export default function VesicleExplorerWorkspace() {
  const { catalogState, datasets, selectedDataset, selectedDatasetId, setSelectedDatasetId } =
    useVesicleCatalog();
  const structureState = useVesicleStructure(selectedDataset);
  const structure = structureState.structure;
  const selectedDatasetLabel =
    selectedDataset?.label ?? selectedDataset?.dataset_id ?? "当前";

  const [displayMode, setDisplayMode] = useState("points");
  const [representationMode, setRepresentationMode] = useState("overview");
  const [residueFilter, setResidueFilter] = useState("all");
  const [leafletFilter, setLeafletFilter] = useState("all");
  const [clipAxis, setClipAxis] = useState("none");
  const [clipSide, setClipSide] = useState("positive");
  const [clipFraction, setClipFraction] = useState(0.5);
  const [cameraResetToken, setCameraResetToken] = useState(0);

  useEffect(() => {
    if (!selectedDataset) {
      return;
    }
    setDisplayMode("points");
    setRepresentationMode("overview");
    setResidueFilter("all");
    setLeafletFilter("all");
    setClipAxis("none");
    setClipSide("positive");
    setClipFraction(0.5);
    setCameraResetToken((token) => token + 1);
  }, [selectedDataset]);

  const residueOptions = useMemo(() => buildResidueFilterOptions(structure), [structure]);
  const renderPayload = useMemo(
    () =>
      buildFilteredRenderPayload(structure, {
        residueFilter,
        leafletFilter,
        displayMode,
        representationMode,
        clipAxis,
        clipSide,
        clipFraction,
      }),
    [
      clipAxis,
      clipFraction,
      clipSide,
      displayMode,
      leafletFilter,
      representationMode,
      residueFilter,
      structure,
    ],
  );

  const clipBounds =
    representationMode === "overview"
      ? (structure?.vesicleBounds ?? structure?.bounds ?? null)
      : (structure?.bounds ?? null);
  const clipThresholdLabel =
    renderPayload?.clipThreshold !== null && renderPayload?.clipThreshold !== undefined
      ? renderPayload.clipThreshold.toFixed(2)
      : "未启用";

  const pageContent =
    catalogState.status === "loading" ? (
      <LoadingState message="正在加载囊泡数据集目录..." />
    ) : catalogState.status === "error" ? (
      <EmptyState
        title="数据集目录不可用"
        message={catalogState.error?.message || "囊泡数据集目录加载失败。"}
      />
    ) : datasets.length === 0 ? (
      <EmptyState
        title="暂无已同步数据集"
        message="后端当前尚未注册囊泡数据集，请先将结构输出同步到前端可视化目录。"
      />
    ) : structureState.status === "loading" ? (
      <LoadingState
        message={`正在加载 ${selectedDatasetLabel} 囊泡结构 GRO 文件...`}
      />
    ) : structureState.status === "error" ? (
      <EmptyState
        title="结构数据不可用"
        message={structureState.error?.message || "所选囊泡 GRO 结构加载失败。"}
      />
    ) : (
      <VesicleExplorerCanvas
        renderPayload={renderPayload}
        cameraResetToken={cameraResetToken}
      />
    );

  return (
    <div className="app-shell">
      <VesicleExplorerHeader
        selectedDataset={selectedDataset}
        structure={structure}
        renderPayload={renderPayload}
        representationMode={representationMode}
        formatCount={formatCount}
      />

      <main className="workspace-layout">
        <section className="workspace-area-left">
          <VesicleExplorerSidebar
            datasets={datasets}
            selectedDataset={selectedDataset}
            selectedDatasetId={selectedDatasetId}
            setSelectedDatasetId={setSelectedDatasetId}
            structure={structure}
            representationMode={representationMode}
            setRepresentationMode={setRepresentationMode}
            displayMode={displayMode}
            setDisplayMode={setDisplayMode}
            onResetCamera={() => setCameraResetToken((token) => token + 1)}
            renderPayload={renderPayload}
            residueOptions={residueOptions}
            residueFilter={residueFilter}
            setResidueFilter={setResidueFilter}
            leafletFilter={leafletFilter}
            setLeafletFilter={setLeafletFilter}
            clipAxis={clipAxis}
            setClipAxis={setClipAxis}
            clipSide={clipSide}
            setClipSide={setClipSide}
            clipFraction={clipFraction}
            setClipFraction={setClipFraction}
            clipBounds={clipBounds}
            clipThresholdLabel={clipThresholdLabel}
            formatCount={formatCount}
          />
        </section>

        <section className="workspace-area-center">
          <div className="center-area">
            <div className="center-view-content">{pageContent}</div>
          </div>
        </section>
      </main>
    </div>
  );
}
