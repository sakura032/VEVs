import { OrbitControls } from "@react-three/drei";
import { Canvas, useThree } from "@react-three/fiber";
import { useLayoutEffect, useRef } from "react";

import EmptyState from "../../../shared/components/common/EmptyState";
import { computeBoundsDiagonal } from "../utils/renderPayload";
import VesiclePointCloud from "./VesiclePointCloud";
import VesicleSpheresRepresentation from "./VesicleSpheresRepresentation";

const SCENE_LIGHTS = {
  ambient: 1.35,
  key: 2.2,
  fill: 1.0,
};

function CameraResetController({ resetToken, structureCenter, structureBounds, controlsRef }) {
  const { camera } = useThree();

  useLayoutEffect(() => {
    const controls = controlsRef.current;
    if (!structureCenter || !structureBounds || !controls) {
      return;
    }
    const diagonal = computeBoundsDiagonal(structureBounds);
    const radius = Math.max(diagonal * 0.5, 1.5);
    const fovRadians = (camera.fov * Math.PI) / 180;
    const distance = (radius / Math.sin(fovRadians / 2)) * 1.2;

    camera.position.set(
      structureCenter.x + distance,
      structureCenter.y + distance * 0.55,
      structureCenter.z + distance,
    );
    camera.lookAt(structureCenter.x, structureCenter.y, structureCenter.z);
    controls.target.set(structureCenter.x, structureCenter.y, structureCenter.z);
    controls.update();
  }, [camera, controlsRef, resetToken, structureBounds, structureCenter]);

  return null;
}

export default function VesicleExplorerCanvas({
  renderPayload,
  cameraResetToken,
}) {
  const orbitControlsRef = useRef(null);

  const sceneBounds = renderPayload?.bounds ?? null;
  const sceneCenter = renderPayload?.center ?? null;
  const pointCount = renderPayload?.count ?? 0;

  if (!renderPayload || pointCount === 0) {
    return (
      <EmptyState
        title="当前无可显示结构"
        message="当前筛选条件过滤掉了所有珠子，请放宽组分、膜叶或剖切条件。"
      />
    );
  }

  return (
    <div className="molecular-canvas">
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 35, near: 0.1, far: 2000 }}>
        <color attach="background" args={["#08131e"]} />
        <ambientLight intensity={SCENE_LIGHTS.ambient} />
        <directionalLight position={[120, 140, 80]} intensity={SCENE_LIGHTS.key} />
        <directionalLight position={[-120, -40, -100]} intensity={SCENE_LIGHTS.fill} />

        <OrbitControls ref={orbitControlsRef} makeDefault enableDamping={false} />

        <CameraResetController
          resetToken={cameraResetToken}
          structureCenter={sceneCenter}
          structureBounds={sceneBounds}
          controlsRef={orbitControlsRef}
        />

        {renderPayload.effectiveDisplayMode === "spheres" ? (
          <VesicleSpheresRepresentation
            positions={renderPayload.positions}
            colors={renderPayload.colors}
            sphereRadius={renderPayload.sphereRadius}
            sphereSegments={10}
          />
        ) : (
          <VesiclePointCloud
            positions={renderPayload.positions}
            colors={renderPayload.colors}
            pointSize={renderPayload.pointSize}
          />
        )}
      </Canvas>
    </div>
  );
}
