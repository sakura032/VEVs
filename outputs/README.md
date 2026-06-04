# Outputs Directory

## 作用

`outputs/` 用于存放程序运行后产生的结果文件。

这部分内容是运行产物，不是核心业务源码。

## 当前主要内容

### `outputs/lr_gnn/`

用于存放模型训练相关结果，例如：

- checkpoint 文件
- `history.json`
- `summary.json`

说明：

- 大体量 checkpoint 默认不作为课程展示素材长期跟踪
- 核心统计结果可以通过导出脚本或后端接口转成更适合展示的形式

### `outputs/vesicle/`

用于存放囊泡建模结果，例如：

- `vesicle.gro`
- `topol.top`

说明：

- 这些结果可以进一步同步到 `frontend/visualization/vesicle/`
- `frontend/visualization/` 中的内容是展示镜像，不是这里的替代品

## 目录原则

1. `outputs/` 保存运行结果
2. `outputs/` 不承担源码职责
3. 面向前端展示的资源可从 `outputs/` 派生，但不应反向定义业务逻辑
