import { lazy } from "react";

const WorkspacePage = lazy(() => import("../features/workspace/components/WorkspacePlaceholder"));
const LrGnnDemoPage = lazy(() => import("../features/lr-gnn-demo/components/LrGnnDemoWorkspace"));
const WholeVesicleExplorerPage = lazy(
  () => import("../features/vesicle-explorer/components/VesicleExplorerWorkspace"),
);

export const appRoutes = [
  {
    id: "workspace",
    label: "项目总览",
    eyebrow: "工程全景",
    description: "汇总工程链路、关键规模指标与两大核心模块入口。",
    element: WorkspacePage,
  },
  {
    id: "lr-gnn-demo",
    label: "LR-GNN 主线分析",
    eyebrow: "智能预测",
    description: "展示配体-受体图建模、训练指标与实时结合概率预测。",
    element: LrGnnDemoPage,
  },
  {
    id: "whole-vesicle-explorer",
    label: "全囊泡结构浏览",
    eyebrow: "三维结构",
    description: "浏览粗粒化囊泡模型，支持膜叶、组分与空间剖切分析。",
    element: WholeVesicleExplorerPage,
  },
];
