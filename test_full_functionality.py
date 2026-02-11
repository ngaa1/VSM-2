from vsm_model import VSMModel

# 测试完整功能
print("测试VSM模型完整功能...")

# 初始化VSM模型
vsm_model = VSMModel('models/excel_data_transformed.db')

# 训练模型（使用少量数据进行测试）
print("\n1. 训练模型...")
vsm_model.train(limit=20)

# 测试搜索
print("\n2. 测试搜索功能...")

# 搜索查询
queries = [
    "AXEDALE project with 288 MWp power",
    "Wind speed 27 m/s",
    "Snow load 0"
]

for query in queries:
    print(f"\n搜索查询: {query}")
    results = vsm_model.search(query, top_k=3)
    
    print(f"找到 {len(results)} 个结果:")
    for i, (similarity, metadata) in enumerate(results):
        print(f"{i+1}. 相似度: {similarity:.4f}")
        print(f"   项目名称: {metadata.get('project_name', 'N/A')}")
        print(f"   功率: {metadata.get('power', 'N/A')}")
        print(f"   风速: {metadata.get('wind_speed', 'N/A')}")
        print(f"   雪载: {metadata.get('snow_load', 'N/A')}")
        print(f"   文件名: {metadata.get('file_name', 'N/A')}")

print("\n完整功能测试完成！")
