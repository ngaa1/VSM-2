from vsm_model import VSMModel

# 测试数据预处理
print("测试数据预处理功能...")

# 初始化VSM模型
vsm_model = VSMModel('models/excel_data_transformed.db')

# 测试预处理数据（限制为10条）
data = vsm_model.preprocess_data(limit=10)

print(f"\n预处理结果：")
print(f"共处理 {len(data)} 条数据")

# 打印前5条数据的示例
print("\n前5条数据示例：")
for i, (text, metadata) in enumerate(data[:5]):
    print(f"\n=== 数据 {i+1} ===")
    print(f"文本内容: {text[:100]}..." if len(text) > 100 else f"文本内容: {text}")
    print(f"项目名称: {metadata.get('project_name', 'N/A')}")
    print(f"功率: {metadata.get('power', 'N/A')}")
    print(f"风速: {metadata.get('wind_speed', 'N/A')}")
    print(f"雪载: {metadata.get('snow_load', 'N/A')}")
    print(f"文件名: {metadata.get('file_name', 'N/A')}")
    print(f"工作表: {metadata.get('sheet_name', 'N/A')}")

print("\n数据预处理测试完成！")
