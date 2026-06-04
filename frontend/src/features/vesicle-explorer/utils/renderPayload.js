import { Color } from "three";

import {
  VESICLE_KIND_CODES,
  VESICLE_LEAFLET_CODES,
} from "../../../lib/loaders/loadGro";
import { RESIDUE_COLOR_HEX, SPHERE_RENDER_LIMIT } from "../constants/catalog";

const countFormatter = new Intl.NumberFormat("zh-CN");
const residueColorMapCache = new WeakMap();
const overviewColorsCache = new WeakMap();

export function formatCount(value) {
  return countFormatter.format(value ?? 0);
}

function clampValue(value, minValue, maxValue) {
  return Math.max(minValue, Math.min(maxValue, value));
}

export function computeBoundsDiagonal(bounds) {
  if (!bounds) {
    return 1;
  }
  const dx = bounds.maxX - bounds.minX;
  const dy = bounds.maxY - bounds.minY;
  const dz = bounds.maxZ - bounds.minZ;
  const diagonal = Math.sqrt(dx * dx + dy * dy + dz * dz);
  return Number.isFinite(diagonal) && diagonal > 0 ? diagonal : 1;
}

function getResidueColorMap(structure) {
  const cachedColorMap = residueColorMapCache.get(structure);
  if (cachedColorMap) {
    return cachedColorMap;
  }

  const colorMap = new Map();
  structure.residueNames.forEach((residueName, residueCode) => {
    colorMap.set(residueCode, new Color(RESIDUE_COLOR_HEX[residueName] ?? RESIDUE_COLOR_HEX.UNK));
  });
  residueColorMapCache.set(structure, colorMap);
  return colorMap;
}

function buildColorArray(residueCodes, colorMap) {
  const colors = new Float32Array(residueCodes.length * 3);
  for (let index = 0; index < residueCodes.length; index += 1) {
    const offset = index * 3;
    const color = colorMap.get(residueCodes[index]);
    colors[offset] = color.r;
    colors[offset + 1] = color.g;
    colors[offset + 2] = color.b;
  }
  return colors;
}

function getOverviewColors(structure) {
  const cachedColors = overviewColorsCache.get(structure);
  if (cachedColors) {
    return cachedColors;
  }

  const colors = buildColorArray(structure.overviewResidueCodes, getResidueColorMap(structure));
  overviewColorsCache.set(structure, colors);
  return colors;
}

export function buildResidueFilterOptions(structure) {
  if (!structure) {
    return [];
  }
  return [
    { value: "all", label: "全部组分" },
    { value: "proteins", label: "仅蛋白" },
    { value: "lipids", label: "仅脂质" },
    ...structure.residueCatalog.map((entry) => ({
      value: entry.name,
      label: `${entry.name}（${formatCount(entry.moleculeCount)} 个分子）`,
    })),
  ];
}

function resolveClipThreshold(bounds, clipAxis, clipFraction) {
  if (clipAxis === "none") {
    return null;
  }
  const axisMeta =
    clipAxis === "x"
      ? { minKey: "minX", maxKey: "maxX" }
      : clipAxis === "y"
        ? { minKey: "minY", maxKey: "maxY" }
        : { minKey: "minZ", maxKey: "maxZ" };
  const axisMin = bounds[axisMeta.minKey];
  const axisMax = bounds[axisMeta.maxKey];
  return axisMin + (axisMax - axisMin) * clipFraction;
}

function resolveRenderSource(structure, representationMode) {
  if (representationMode === "overview") {
    return {
      count: structure.overviewCount,
      positions: structure.overviewPositions,
      residueCodes: structure.overviewResidueCodes,
      kindCodes: structure.overviewKindCodes,
      leafletCodes: structure.overviewLeafletCodes,
      center: structure.overviewCenter,
      bounds: structure.overviewBounds,
    };
  }

  return {
    count: structure.atomCount,
    positions: structure.positions,
    residueCodes: structure.residueCodes,
    kindCodes: structure.kindCodes,
    leafletCodes: structure.leafletCodes,
    center: structure.center,
    bounds: structure.bounds,
  };
}

function forEachRenderablePoint(source, structure, axisIndex, includeEntry, visitor) {
  for (let pointIndex = 0; pointIndex < source.count; pointIndex += 1) {
    const residueCode = source.residueCodes[pointIndex];
    const kindCode = source.kindCodes[pointIndex];
    const leafletCode = source.leafletCodes[pointIndex];
    const residueName = structure.residueNames[residueCode];
    const offset = pointIndex * 3;
    const x = source.positions[offset];
    const y = source.positions[offset + 1];
    const z = source.positions[offset + 2];

    if (
      !includeEntry({
        kindCode,
        leafletCode,
        residueName,
        coordinate: axisIndex === -1 ? 0 : source.positions[offset + axisIndex],
      })
    ) {
      continue;
    }

    visitor({ x, y, z, residueCode });
  }
}

function resolveRenderNote(displayMode, effectiveDisplayMode, count, representationMode) {
  if (displayMode === "spheres" && effectiveDisplayMode === "points") {
    return `当前筛选后仍有 ${formatCount(count)} 个标记点，系统已自动回退为点云渲染。若需启用局部球体，请继续收窄筛选或增加剖切。`;
  }
  if (representationMode === "overview") {
    return "总览模式会将脂质渲染为分子中心标记、将蛋白渲染为珠子云，以保证整个囊泡壳层在全局尺度下清晰可读。";
  }
  return null;
}

export function buildFilteredRenderPayload(
  structure,
  {
    residueFilter,
    leafletFilter,
    displayMode,
    representationMode,
    clipAxis,
    clipSide,
    clipFraction,
  },
) {
  if (!structure) {
    return null;
  }

  const axisIndex = clipAxis === "x" ? 0 : clipAxis === "y" ? 1 : clipAxis === "z" ? 2 : -1;
  const source = resolveRenderSource(structure, representationMode);
  const baseBounds =
    representationMode === "overview"
      ? (structure.vesicleBounds ?? source.bounds ?? structure.bounds)
      : structure.bounds;
  const clipThreshold = resolveClipThreshold(baseBounds, clipAxis, clipFraction);

  const includeEntry = ({ kindCode, leafletCode, residueName, coordinate }) => {
    if (residueFilter === "proteins" && kindCode !== VESICLE_KIND_CODES.protein) {
      return false;
    }
    if (residueFilter === "lipids" && kindCode !== VESICLE_KIND_CODES.lipid) {
      return false;
    }
    if (
      residueFilter !== "all" &&
      residueFilter !== "proteins" &&
      residueFilter !== "lipids" &&
      residueName !== residueFilter
    ) {
      return false;
    }

    if (leafletFilter === "outer" && leafletCode !== VESICLE_LEAFLET_CODES.outer) {
      return false;
    }
    if (leafletFilter === "inner" && leafletCode !== VESICLE_LEAFLET_CODES.inner) {
      return false;
    }
    if (leafletFilter === "protein" && leafletCode !== VESICLE_LEAFLET_CODES.protein) {
      return false;
    }

    if (axisIndex !== -1 && clipThreshold !== null) {
      if (clipSide === "positive" && coordinate < clipThreshold) {
        return false;
      }
      if (clipSide === "negative" && coordinate > clipThreshold) {
        return false;
      }
    }

    return true;
  };

  const isDefaultOverview =
    representationMode === "overview" &&
    residueFilter === "all" &&
    leafletFilter === "all" &&
    clipAxis === "none";

  if (isDefaultOverview) {
    const diagonal = computeBoundsDiagonal(source.bounds);
    const effectiveDisplayMode =
      displayMode === "spheres" && source.count > SPHERE_RENDER_LIMIT ? "points" : displayMode;

    return {
      count: source.count,
      positions: source.positions,
      colors: getOverviewColors(structure),
      center: source.center,
      bounds: source.bounds,
      effectiveDisplayMode,
      pointSize: clampValue(diagonal / 320, 0.2, 0.58),
      sphereRadius: clampValue(diagonal / 520, 0.1, 0.26),
      note: resolveRenderNote(displayMode, effectiveDisplayMode, source.count, representationMode),
      clipThreshold,
    };
  }

  const residueColorMap = getResidueColorMap(structure);

  let includedCount = 0;
  let sumX = 0;
  let sumY = 0;
  let sumZ = 0;
  let minX = Number.POSITIVE_INFINITY;
  let maxX = Number.NEGATIVE_INFINITY;
  let minY = Number.POSITIVE_INFINITY;
  let maxY = Number.NEGATIVE_INFINITY;
  let minZ = Number.POSITIVE_INFINITY;
  let maxZ = Number.NEGATIVE_INFINITY;

  forEachRenderablePoint(source, structure, axisIndex, includeEntry, ({ x, y, z }) => {
    includedCount += 1;
    sumX += x;
    sumY += y;
    sumZ += z;
    minX = Math.min(minX, x);
    maxX = Math.max(maxX, x);
    minY = Math.min(minY, y);
    maxY = Math.max(maxY, y);
    minZ = Math.min(minZ, z);
    maxZ = Math.max(maxZ, z);
  });

  if (includedCount === 0) {
    return {
      count: 0,
      positions: new Float32Array(0),
      colors: new Float32Array(0),
      center: null,
      bounds: null,
      effectiveDisplayMode: "points",
      pointSize: 0.2,
      sphereRadius: 0.12,
      note: "当前筛选条件过滤掉了所有珠子。",
      clipThreshold,
    };
  }

  const positions = new Float32Array(includedCount * 3);
  const colors = new Float32Array(includedCount * 3);
  let writeIndex = 0;

  forEachRenderablePoint(source, structure, axisIndex, includeEntry, ({ x, y, z, residueCode }) => {
    const targetOffset = writeIndex * 3;
    positions[targetOffset] = x;
    positions[targetOffset + 1] = y;
    positions[targetOffset + 2] = z;

    const color = residueColorMap.get(residueCode);
    colors[targetOffset] = color.r;
    colors[targetOffset + 1] = color.g;
    colors[targetOffset + 2] = color.b;
    writeIndex += 1;
  });

  const bounds = { minX, maxX, minY, maxY, minZ, maxZ };
  const diagonal = computeBoundsDiagonal(bounds);
  const pointSize =
    representationMode === "overview"
      ? clampValue(diagonal / 320, 0.2, 0.58)
      : clampValue(diagonal / 420, 0.16, 0.42);
  const sphereRadius =
    representationMode === "overview"
      ? clampValue(diagonal / 520, 0.1, 0.26)
      : clampValue(diagonal / 620, 0.08, 0.22);

  let effectiveDisplayMode = displayMode;
  if (displayMode === "spheres" && includedCount > SPHERE_RENDER_LIMIT) {
    effectiveDisplayMode = "points";
  }

  return {
    count: includedCount,
    positions,
    colors,
    center: {
      x: sumX / includedCount,
      y: sumY / includedCount,
      z: sumZ / includedCount,
    },
    bounds,
    effectiveDisplayMode,
    pointSize,
    sphereRadius,
    note: resolveRenderNote(displayMode, effectiveDisplayMode, includedCount, representationMode),
    clipThreshold,
  };
}
