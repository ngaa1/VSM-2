from vsm_model import VSMModel

# 测试文本向量化
print("测试文本向量化功能...")

# 初始化VSM模型
vsm_model = VSMModel('models/excel_data_transformed.db')

# 测试文本
test_texts = [
    "Project: AXEDALE Power: 288 MWp Wind Speed: 27 m/s",
    "Project: TEST Power: 100 MWp Wind Speed: 20 m/s",
    "Snow Load: 0 Power: 500 MWp"
]

print("测试文本:")
for i, text in enumerate(test_texts):
    print(f"{i+1}. {text}")

# 向量化文本
vectors = vsm_model.vectorize_texts(test_texts)

print(f"\n向量化结果：")
print(f"生成的向量数量: {len(vectors)}")
print(f"每个向量的维度: {len(vectors[0]) if vectors.size > 0 else 0}")

# 打印向量的前10个元素
if vectors.size > 0:
    print("\n向量示例（前10个元素）:")
    for i, vector in enumerate(vectors):
        print(f"向量 {i+1}: {vector[:10]}")

print("\n文本向量化测试完成！")
