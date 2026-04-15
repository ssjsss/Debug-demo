# Demo User Service

一个用于测试 **agentfix** 工具的 Python Demo 项目。该项目包含可触发的 bug 和完整的日志生成机制。

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

pip install -e ".[dev]"
```

### 2. 初始化 Git 仓库（agentfix 需要）

```bash
git init
git add .
git commit -m "Initial commit: demo service with intentional bugs"
```

## Bug 类型说明

| Bug # | 类型 | 文件 | 触发命令 |
|-------|------|------|----------|
| 1 | `AttributeError` | `repository.py:42` | `--bug keyerror` |
| 2 | `AttributeError` | `repository.py:62` | `--bug attribute-error` |
| 3 | `TypeError` | `repository.py:80` | `--bug type-error` |
| 4 | `ModuleNotFoundError` | `repository.py:96` | `--bug import-error` |
| 5 | `TypeError (NoneType)` | `repository.py:110` | `--bug nonetype` |

## 使用方法

### 触发 bug（查看实际错误）

```bash
# 触发单个 bug
python -m demo_service.app trigger --bug attribute-error

# 触发所有 bug
python trigger_bugs.py --all
```

### 生成事故日志（用于 agentfix）

```bash
# 生成所有类型的日志文件
python trigger_bugs.py --generate-logs

# 生成单个类型日志
python -m demo_service.app generate-log --bug-type attribute_error -o incident.log
```

### 运行测试

```bash
pytest -v
```

## 配合 agentfix 使用

### 分析模式（只分析不修复）

```bash
agentfix analyze --repo /path/to/demo-service --log-file incident_logs/attribute-error-incident.log
```

### 完整修复流程

```bash
export OPENAI_API_KEY="your-key"
export GITHUB_TOKEN="your-token"

agentfix run \
    --repo /path/to/demo-service \
    --log-file incident_logs/attribute-error-incident.log \
    --base-branch main
```

### 只做验证

```bash
agentfix validate --repo /path/to/demo-service --files src/demo_service/repository.py
```

## 项目结构

```
demo-user-service/
├── src/
│   └── demo_service/
│       ├── __init__.py          # 包初始化
│       ├── models.py            # Pydantic 数据模型
│       ├── repository.py        # 数据访问层（含 bug）
│       ├── profile_service.py   # 用户档案服务（含 NoneType bug）
│       ├── service.py           # 业务逻辑层
│       └── app.py               # CLI 入口 & 日志生成
├── tests/
│   ├── __init__.py
│   ├── test_repository.py       # Repository 测试
│   ├── test_service.py          # Service 测试
│   └── test_profile_service.py  # Profile 服务测试
├── incident_logs/               # 生成的日志目录（运行后）
├── pyproject.toml
├── trigger_bugs.py              # 批量触发/生成脚本
└── README.md
```
