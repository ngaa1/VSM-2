from vsm_model import VSMModel

"""
VSM模型使用示例

这个脚本展示了如何使用VSMModel类进行：
1. 模型初始化
2. 训练模型（构建索引）
3. 保存和加载索引
4. 执行相似度搜索
5. 处理搜索结果
"""

# 1. 初始化VSM模型
print("1. 初始化VSM模型...")
vsm_model = VSMModel('models/excel_data_transformed.db')

# 2. 训练模型（使用IVF索引处理大规模数据）
print("\n2. 训练模型...")
# 使用IVF索引处理大规模数据
# vsm_model.train(limit=1000, use_ivf=True, nlist=100)
# 对于测试，使用较小的数据集和Flat索引
vsm_model.train(limit=50, use_ivf=False)

# 3. 保存索引（训练过程中已自动保存）
print("\n3. 索引已自动保存到 models/vsm_faiss_index.bin")

# 4. 加载索引（如果需要）
print("\n4. 加载索引...")
vsm_model.load_index()

# 5. 执行相似度搜索
print("\n5. 执行相似度搜索...")

# 搜索查询示例
queries = [
    "AXEDALE project with 288 MWp power",
    "Wind speed 27 m/s",
    "Snow load 0",
    "Project with high power"
]

for query in queries:
    print(f"\n搜索查询: {query}")
    # 执行搜索
    results = vsm_model.search(query, top_k=5, nprobe=10)
    
    # 处理搜索结果
    print(f"找到 {len(results)} 个结果:")
    for i, (similarity, metadata) in enumerate(results):
        print(f"{i+1}. 相似度: {similarity:.4f}")
        print(f"   项目名称: {metadata.get('project_name', 'N/A')}")
        print(f"   功率: {metadata.get('power', 'N/A')}")
        print(f"   风速: {metadata.get('wind_speed', 'N/A')}")
        print(f"   雪载: {metadata.get('snow_load', 'N/A')}")
        print(f"   文件名: {metadata.get('file_name', 'N/A')}")
        print(f"   工作表: {metadata.get('sheet_name', 'N/A')}")

# 6. 批量搜索示例
print("\n6. 批量搜索示例...")
batch_queries = ["Wind speed", "Snow load"]

for query in batch_queries:
    results = vsm_model.search(query, top_k=3)
    print(f"\n查询 '{query}' 找到 {len(results)} 个结果")

print("\nVSM模型使用示例完成！")
