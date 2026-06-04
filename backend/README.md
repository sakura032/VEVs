# Backend Service

## 作用

`backend/` 目录用于承接项目的 Flask 服务层。

所有 API 都通过 `backend/` 调用 `src/` 中已经存在的业务能力，而不是复制一份逻辑。

## 目录职责

- `app.py`
  Flask 应用工厂入口
- `routes/`
  路由注册与接口分发
- `services/`
  服务层编排逻辑，负责调用 `src/` 的能力
- `schemas/`
  请求体和响应体的结构约定

## 已实现接口

1. `GET /api/health`
2. `GET /api/summary`
3. `GET /api/lr-gnn/demo`
4. `POST /api/lr-gnn/predict`
5. `GET /api/vesicle/datasets`

## 运行方式

推荐直接使用仓库脚本运行：

```bash
./scripts/run_backend.sh
```

如果需要手动运行，也可以：

```bash
python -m backend.app
```

或：

```bash
flask --app backend.app:create_app run --debug
```

默认解释器建议使用：

```bash
/home/sakura0329/miniconda3/envs/dgl_c/bin/python
```

## 设计原则

1. `backend/` 不重复实现 `src/` 中的业务逻辑
2. 先做轻量接口，不引入数据库和账号系统
3. 统一返回 JSON，服务前端展示页
4. 保持课程设计所需的简洁性和可讲解性
