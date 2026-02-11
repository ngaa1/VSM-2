# VSM (Vector Space Model) 数据建模系统

## 项目概述

VSM数据建模系统是一个基于向量空间模型的信息检索系统，用于处理和搜索Excel数据转换后的结构化数据。该系统采用FAISS向量索引和SQLite元数据存储的架构，提供高效的相似度搜索功能。

### 主要功能

- 从SQLite数据库中提取和预处理数据
- 使用文本向量化技术将数据转换为向量表示
- 构建FAISS向量索引以实现高效的相似度搜索
- 支持Flat索引（适合小规模数据）和IVF索引（适合大规模数据）
- 提供灵活的搜索接口，支持自定义搜索参数
- 集成火山引擎ARK模型进行文本向量化（可选）

## 系统架构

```
+------------------------+
| SQLite元数据存储       |
+------------------------+
            |
            v
+------------------------+
| 数据预处理模块         |
+------------------------+
            |
            v
+------------------------+
| 文本向量化模块         |
+------------------------+
            |
            v
+------------------------+
| FAISS向量索引          |
+------------------------+
            |
            v
+------------------------+
| 相似度搜索模块         |
+------------------------+
```

## 安装说明

### 依赖库

- Python 3.8+
- faiss-cpu
- numpy
- pandas
- requests
- sqlite3 (Python标准库)

### 安装命令

```bash
pip install faiss-cpu numpy pandas requests
```

### 环境变量

如果使用火山引擎ARK模型进行文本向量化，需要设置以下环境变量：

```bash
# Windows
set ARK_API_KEY="your_api_key"

# Linux/Mac
export ARK_API_KEY="your_api_key"
```

## 快速开始

### 1. 初始化模型

```python
from vsm_model import VSMModel

# 初始化VSM模型
vsm_model = VSMModel('models/excel_data_transformed.db')
```

### 2. 训练模型

```python
# 训练模型（使用Flat索引，适合小规模数据）
vsm_model.train(limit=100)

# 训练模型（使用IVF索引，适合大规模数据）
# vsm_model.train(limit=1000, use_ivf=True, nlist=100)
```

### 3. 执行搜索

```python
# 执行相似度搜索
results = vsm_model.search("AXEDALE project with 288 MWp power", top_k=5)

# 处理搜索结果
for similarity, metadata in results:
    print(f"相似度: {similarity:.4f}")
    print(f"项目名称: {metadata.get('project_name', 'N/A')}")
    print(f"功率: {metadata.get('power', 'N/A')}")
    print(f"风速: {metadata.get('wind_speed', 'N/A')}")
    print(f"雪载: {metadata.get('snow_load', 'N/A')}")
```

### 4. 保存和加载索引

```python
# 保存索引（训练过程中已自动保存）
vsm_model.save_index()

# 加载索引
vsm_model.load_index()
```

## API参考

### VSMModel类

#### 初始化

```python
VSMModel(db_path, index_path='models/vsm_faiss_index.bin')
```

- `db_path`: SQLite数据库路径
- `index_path`: FAISS索引保存路径

#### 训练方法

```python
train(limit=None, use_ivf=False, nlist=100)
```

- `limit`: 限制处理的数据量
- `use_ivf`: 是否使用IVF索引（适合大规模数据）
- `nlist`: IVF索引的聚类数量

#### 搜索方法

```python
search(query, top_k=5, nprobe=10)
```

- `query`: 查询文本
- `top_k`: 返回前k个结果
- `nprobe`: 搜索时查询的聚类数量（仅适用于IVF索引）

## 性能优化

### 大规模数据处理

- 使用`use_ivf=True`启用IVF索引
- 调整`nlist`参数以平衡索引大小和搜索速度
- 使用较大的`nprobe`值以获得更准确的搜索结果

### 内存使用优化

- 使用`limit`参数限制处理的数据量
- 批处理向量化，减少内存占用
- 定期保存索引，避免重复计算

## 故障排除

### 常见问题

1. **API调用失败**
   - 检查网络连接
   - 验证ARK_API_KEY是否正确设置
   - 检查API请求格式是否正确

2. **索引构建失败**
   - 检查数据格式是否正确
   - 确保数据量不过大导致内存不足
   - 尝试使用IVF索引处理大规模数据

3. **搜索结果不准确**
   - 调整搜索参数`nprobe`
   - 检查文本向量化质量
   - 考虑使用更复杂的向量化模型

## 示例代码

请参考`vsm_usage_example.py`文件，该文件包含了完整的使用示例。

## 许可证

本项目采用MIT许可证。

## 联系方式

如有任何问题或建议，请联系项目维护人员。
