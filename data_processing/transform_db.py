import sqlite3
import shutil
import os
from collections import defaultdict

def transform_database(input_db_path, output_db_path):
    """
    转换数据库格式：
    1. 读取 param_name 和 param_value 两列
    2. 将 param_name 中的每个元素（去重且排序）作为新增列
    3. 填充对应的 param_value
    4. 删除 param_name 和 param_value 列
    5. 对数据进行去重（不考虑 id，其他条目完全重复算重复）
    """
    
    # 如果输出文件已存在，先删除
    if os.path.exists(output_db_path):
        os.remove(output_db_path)
    
    # 复制原数据库
    shutil.copy2(input_db_path, output_db_path)
    print(f"已复制数据库到: {output_db_path}")
    
    # 连接新数据库
    conn = sqlite3.connect(output_db_path)
    cursor = conn.cursor()
    
    # 1. 获取所有唯一的 param_name（去重且排序）
    cursor.execute("""
        SELECT DISTINCT param_name 
        FROM excel_key_data 
        WHERE param_name IS NOT NULL 
        ORDER BY param_name
    """)
    param_names = [row[0] for row in cursor.fetchall()]
    print(f"共有 {len(param_names)} 个唯一的 param_name")
    
    # 2. 获取原表的所有列（除了 param_name 和 param_value）
    cursor.execute("PRAGMA table_info(excel_key_data)")
    all_columns = cursor.fetchall()
    
    # 保留的列（排除 param_name 和 param_value）
    keep_columns = []
    keep_column_names = []
    for col in all_columns:
        col_name = col[1]
        if col_name not in ['param_name', 'param_value']:
            keep_columns.append(col)
            keep_column_names.append(col_name)
    
    print(f"保留的列: {keep_column_names}")
    
    # 3. 获取所有数据并按原始行分组
    # 使用 row_index 和 file_path 等字段来识别同一行数据
    cursor.execute("""
        SELECT * FROM excel_key_data
    """)
    all_data = cursor.fetchall()
    
    # 获取列名
    cursor.execute("PRAGMA table_info(excel_key_data)")
    column_info = cursor.fetchall()
    col_name_to_idx = {col[1]: idx for idx, col in enumerate(column_info)}
    
    # 4. 按原始行分组数据（使用 project_id, file_path, sheet_name, row_index 作为分组键）
    # 这样同一 Excel 行的不同 param_name 会被合并到一行
    grouped_data = defaultdict(dict)

    for row in all_data:
        # 构建分组键（标识原始行）
        project_id = row[col_name_to_idx['project_id']]
        file_path = row[col_name_to_idx['file_path']]
        sheet_name = row[col_name_to_idx['sheet_name']]
        row_index = row[col_name_to_idx['row_index']]

        group_key = (project_id, file_path, sheet_name, row_index)
        
        # 存储该行的基础数据
        if 'base_data' not in grouped_data[group_key]:
            grouped_data[group_key]['base_data'] = row
            grouped_data[group_key]['params'] = {}
        
        # 获取 param_name 和 param_value
        param_name = row[col_name_to_idx['param_name']]
        param_value = row[col_name_to_idx['param_value']]
        
        if param_name is not None:
            grouped_data[group_key]['params'][param_name] = param_value
    
    print(f"分组后共有 {len(grouped_data)} 行数据")
    
    # 5. 创建新表结构
    # 删除旧表
    cursor.execute("DROP TABLE IF EXISTS excel_key_data_new")
    
    # 构建新表的列定义
    new_columns_def = []
    new_column_names = []
    
    for col in keep_columns:
        col_name = col[1]
        col_type = col[2]
        col_notnull = col[3]
        col_default = col[4]
        col_pk = col[5]
        
        # 跳过 id 列，让 SQLite 自动生成
        if col_name == 'id':
            new_columns_def.append("id INTEGER PRIMARY KEY AUTOINCREMENT")
            new_column_names.append('id')
            continue
        
        col_def = f"{col_name} {col_type}"
        if col_notnull:
            col_def += " NOT NULL"
        if col_default is not None:
            col_def += f" DEFAULT '{col_default}'"
        if col_pk:
            col_def += " PRIMARY KEY"
        
        new_columns_def.append(col_def)
        new_column_names.append(col_name)
    
    # 添加 param_name 作为新列
    for param_name in param_names:
        # 清理列名（去除特殊字符）
        safe_param_name = param_name.replace(' ', '_').replace('/', '_').replace('(', '_').replace(')', '_').replace('-', '_')
        new_columns_def.append(f"'{safe_param_name}' TEXT")
        new_column_names.append(safe_param_name)
    
    create_table_sql = f"""
        CREATE TABLE excel_key_data_new (
            {', '.join(new_columns_def)}
        )
    """
    cursor.execute(create_table_sql)
    print("已创建新表")
    
    # 6. 插入数据
    insert_columns = []
    for col_name in new_column_names:
        if col_name == 'id':
            continue
        insert_columns.append(f"'{col_name}'")
    
    placeholders = ', '.join(['?' for _ in insert_columns])
    insert_sql = f"""
        INSERT INTO excel_key_data_new ({', '.join(insert_columns)})
        VALUES ({placeholders})
    """
    
    # 准备插入的数据
    rows_to_insert = []
    seen_rows = set()  # 用于去重
    
    for group_key, group_info in grouped_data.items():
        base_row = group_info['base_data']
        params = group_info['params']
        
        # 构建新行数据
        new_row = []
        row_tuple_parts = []  # 用于去重判断
        
        for col_name in new_column_names:
            if col_name == 'id':
                continue
            
            if col_name in keep_column_names and col_name != 'id':
                # 从原行获取数据
                idx = col_name_to_idx[col_name]
                value = base_row[idx]
                new_row.append(value)
                if col_name != 'id':  # id 不参与去重判断
                    row_tuple_parts.append(str(value) if value is not None else '')
            else:
                # 从 param_name 映射获取数据
                # 找到对应的原始 param_name
                original_param_name = None
                for pn in param_names:
                    safe_pn = pn.replace(' ', '_').replace('/', '_').replace('(', '_').replace(')', '_').replace('-', '_')
                    if safe_pn == col_name:
                        original_param_name = pn
                        break
                
                if original_param_name and original_param_name in params:
                    new_row.append(params[original_param_name])
                    row_tuple_parts.append(str(params[original_param_name]))
                else:
                    new_row.append(None)
                    row_tuple_parts.append('')
        
        # 去重检查
        row_tuple = tuple(row_tuple_parts)
        if row_tuple not in seen_rows:
            seen_rows.add(row_tuple)
            rows_to_insert.append(new_row)
    
    print(f"去重前: {len(grouped_data)} 行, 去重后: {len(rows_to_insert)} 行")
    
    # 批量插入数据
    batch_size = 1000
    for i in range(0, len(rows_to_insert), batch_size):
        batch = rows_to_insert[i:i+batch_size]
        cursor.executemany(insert_sql, batch)
        conn.commit()
        print(f"已插入 {min(i+batch_size, len(rows_to_insert))}/{len(rows_to_insert)} 行")
    
    # 7. 删除旧表，重命名新表
    cursor.execute("DROP TABLE excel_key_data")
    cursor.execute("ALTER TABLE excel_key_data_new RENAME TO excel_key_data")
    
    conn.commit()
    conn.close()
    
    print(f"\n转换完成！新数据库: {output_db_path}")
    print(f"新增列数: {len(param_names)}")
    print(f"最终数据行数: {len(rows_to_insert)}")

if __name__ == "__main__":
    input_db = "excel_data.db"
    
    # 确保 models 目录存在
    models_dir = "models"
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)
    
    output_db = os.path.join(models_dir, "excel_data_transformed.db")
    transform_database(input_db, output_db)
