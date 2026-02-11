import sys
import os
# 获取项目根目录 (VSM/)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import os
import sqlite3
import pandas as pd
import logging
import uuid
import time
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from data_processing.key_data_extractor import extract_key_data_from_row, extract_reaction_from_row, extract_design_from_row
from data_processing.report_generator import generate_report

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def find_excel_files(directory, keyword):
    """查找目录及其子目录中包含特定关键字的Excel文件"""
    excel_files = []
    logging.info(f"Starting to search for Excel files containing keyword '{keyword}' in directory '{directory}'...")
    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                if keyword.lower() in file.lower() and (file.endswith('.xlsx') or file.endswith('.xls')):
                    file_path = os.path.join(root, file)
                    excel_files.append(file_path)
                    logging.debug(f"Found Excel file: {file_path}")
        logging.info(f"Found {len(excel_files)} Excel files")
    except Exception as e:
        logging.error(f"Error searching for Excel files: {str(e)}")
    return excel_files

def create_database(db_name):
    """创建SQLite数据库并初始化表结构"""
    logging.info(f"Creating database '{db_name}'...")
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        # 创建合并后的表结构，包含原始数据和关键数据字段
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS excel_key_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT,
            file_path TEXT,
            file_name TEXT,
            file_modified_time TEXT,
            file_created_time TEXT,
            sheet_name TEXT,
            row_index INTEGER,
            row_data TEXT,
            is_valid BOOLEAN,
            original_key TEXT,
            param_category TEXT,
            param_name TEXT,
            param_value TEXT,
            param_unit TEXT
        )
        ''')
        
        conn.commit()
        logging.info(f"Database '{db_name}' created successfully")
        return conn
    except Exception as e:
        logging.error(f"Error creating database: {str(e)}")
        raise

def is_valid_row(row):
    """判断行数据是否有效"""
    # 检查是否为空行
    if row.isnull().all():
        return False
    
    # # 检查是否为表头行（根据实际情况调整）
    # # 这里简单判断是否包含常见表头关键字
    # header_keywords = ['Project Name', 'Slope', 'Wind Speed', 'Snow Load', 'Module']
    # for col in row:
    #     if pd.notnull(col):
    #         col_str = str(col)
    #         for keyword in header_keywords:
    #             if keyword in col_str:
    #                 return False
    
    # # 检查是否为合计行
    # total_keywords = ['Total', '合计', 'Summary']
    # for col in row:
    #     if pd.notnull(col):
    #         col_str = str(col)
    #         for keyword in total_keywords:
    #             if keyword in col_str:
    #                 return False
    
    return True



def process_single_file(file_path, db_name):
    """处理单个Excel文件（可并行执行）"""
    logging.info(f"Starting to process file: {file_path}")
    start_time = time.time()
    
    # 性能监控变量
    read_time = 0
    process_time = 0
    db_time = 0
    
    try:
        # 生成唯一的project_id
        project_id = str(uuid.uuid4())
        logging.info(f"Generated project_id for file: {project_id}")
        
        # 获取文件信息
        file_name = os.path.basename(file_path)
        file_modified_time = os.path.getmtime(file_path)
        file_created_time = os.path.getctime(file_path)
        
        # 转换时间戳为可读格式
        from datetime import datetime
        file_modified_time = datetime.fromtimestamp(file_modified_time).strftime('%Y-%m-%d %H:%M:%S')
        file_created_time = datetime.fromtimestamp(file_created_time).strftime('%Y-%m-%d %H:%M:%S')
        
        # 读取所有工作表 - 测量读取时间
        read_start = time.time()
        excel_file = pd.ExcelFile(file_path)
        logging.info(f"File contains {len(excel_file.sheet_names)} sheets")
        
        all_data_to_insert = []
        # 统计变量
        total_count = 0
        valid_count = 0
        extracted_key_count = 0
        valid_no_key_count = 0
        
        for sheet_name in excel_file.sheet_names:
            logging.info(f"Processing sheet: {sheet_name}")
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            logging.info(f"Sheet '{sheet_name}' contains {len(df)} rows of data")
            
            # 处理数据 - 测量处理时间
            process_start = time.time()
            data_to_insert = []
            
            for index, row in df.iterrows():
                total_count += 1
                # 检查行数据是否有效
                is_valid = is_valid_row(row)
                if is_valid:
                    valid_count += 1
                row_data = row.to_json()
                
                # 直接提取关键数据
                key_data_items = []
                reaction_data_items = []
                design_data_items = []
                if is_valid:
                    key_data_items = extract_key_data_from_row(row_data, index)
                    extracted_key_count += len(key_data_items)
                    
                    # 提取反力数据
                    reaction_data_items = extract_reaction_from_row(row_data, index)
                    extracted_key_count += len(reaction_data_items)
                    
                    # 提取设计数据
                    design_data_items = extract_design_from_row(row_data, index)
                    extracted_key_count += len(design_data_items)
                    
                    # 统计有效但没有提取到关键数据的行
                    if not key_data_items and not reaction_data_items and not design_data_items:
                        valid_no_key_count += 1
                
                # 如果没有提取到关键数据，插入一行空关键数据
                if not key_data_items and not reaction_data_items and not design_data_items:
                    data_to_insert.append((
                        project_id, file_path, file_name, file_modified_time, 
                        file_created_time, sheet_name, index, row_data, is_valid,
                        None, None, None, None, None
                    ))
                else:
                    # 为每个提取到的关键数据插入一行
                    for key_data in key_data_items:
                        data_to_insert.append((
                            project_id, file_path, file_name, file_modified_time, 
                            file_created_time, sheet_name, key_data['row_index'], row_data, is_valid,
                            key_data['original_key'], key_data['param_category'], 
                            key_data['param_name'], key_data['param_value'], 
                            key_data['param_unit']
                        ))
                    
                    # 为每个提取到的反力数据插入一行
                    for reaction_data in reaction_data_items:
                        data_to_insert.append((
                            project_id, file_path, file_name, file_modified_time, 
                            file_created_time, sheet_name, reaction_data['row_index'], row_data, is_valid,
                            reaction_data['original_key'], reaction_data['param_category'], 
                            reaction_data['param_name'], reaction_data['param_value'], 
                            reaction_data['param_unit']
                        ))
                    
                    # 为每个提取到的设计数据插入一行
                    for design_data in design_data_items:
                        data_to_insert.append((
                            project_id, file_path, file_name, file_modified_time, 
                            file_created_time, sheet_name, design_data['row_index'], row_data, is_valid,
                            design_data['original_key'], design_data['param_category'], 
                            design_data['param_name'], design_data['param_value'], 
                            design_data['param_unit']
                        ))
            
            process_time += time.time() - process_start
            all_data_to_insert.extend(data_to_insert)
            logging.info(f"Successfully processed sheet: {sheet_name}")
        
        # 计算百分比
        valid_no_key_ratio_valid = (valid_no_key_count / valid_count) if valid_count > 0 else 0
        valid_no_key_ratio_total = (valid_no_key_count / total_count) if total_count > 0 else 0
        
        logging.info(f"Valid rows: {valid_count}, Total rows: {total_count}, Clean data ratio: {valid_count/total_count:.2%}")
        logging.info(f"Extracted {extracted_key_count} key data items from file")
        logging.info(f"Valid rows without key data: {valid_no_key_count}, Ratio to valid rows: {valid_no_key_ratio_valid:.2%}, Ratio to total rows: {valid_no_key_ratio_total:.2%}")
        
        read_time += time.time() - read_start
        
        # 数据库写入 - 测量写入时间
        db_start = time.time()
        # 为每个进程创建自己的数据库连接，使用WAL模式减少锁竞争
        conn = sqlite3.connect(db_name, timeout=30)
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA synchronous=NORMAL')
        
        cursor = conn.cursor()
        cursor.execute('BEGIN TRANSACTION')
        
        # 批量插入所有数据到合并后的表
        cursor.executemany('''
        INSERT INTO excel_key_data (project_id, file_path, file_name, file_modified_time, file_created_time, 
                                 sheet_name, row_index, row_data, is_valid, original_key, param_category, 
                                 param_name, param_value, param_unit)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', all_data_to_insert)
        
        conn.commit()
        logging.info(f"Successfully inserted {len(all_data_to_insert)} rows into excel_key_data table")
        db_time += time.time() - db_start
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # 打印性能分析
        logging.info(f"Performance analysis for {file_name}:")
        logging.info(f"  Total time: {processing_time:.2f} seconds")
        logging.info(f"  File read time: {read_time:.2f} seconds ({read_time/processing_time:.1%})")
        logging.info(f"  Data processing time: {process_time:.2f} seconds ({process_time/processing_time:.1%})")
        logging.info(f"  Database write time: {db_time:.2f} seconds ({db_time/processing_time:.1%})")
        
        logging.info(f"File processing completed: {file_path}")
        logging.info(f"Processing time for {file_name}: {processing_time:.2f} seconds")
        return {
            'file_path': file_path,
            'file_name': file_name,
            'processing_time': processing_time,
            'success': True,
            'total_count': total_count,
            'valid_count': valid_count,
            'valid_no_key_count': valid_no_key_count,
            'extracted_key_count': extracted_key_count
        }
    except Exception as e:
        end_time = time.time()
        processing_time = end_time - start_time
        logging.error(f"Error processing file {file_path}: {str(e)}")
        return {
            'file_path': file_path,
            'file_name': os.path.basename(file_path),
            'processing_time': processing_time,
            'success': False,
            'error': str(e),
            'total_count': 0,
            'valid_count': 0,
            'valid_no_key_count': 0,
            'extracted_key_count': 0
        }
    finally:
        if 'conn' in locals():
            conn.close()

def main(directory=None, keyword=None, db_name=None, debug=False, report_file='process_report.txt', use_parallel=True, max_workers=None, enable_logging=True, overwrite_db=True):
    """主函数"""
    # 配置参数
    if directory is None:
        directory = rf'e:\app_dev\VSM search engine'  # Target directory
    if keyword is None:
        keyword = 'profiles'  # Keyword
    if db_name is None:
        db_name = 'excel_data.db'  # Database name
    
    # 控制日志功能
    if enable_logging:
        # 如果启用调试模式，设置日志级别为DEBUG，否则设置为INFO
        logging.getLogger().setLevel(logging.DEBUG if debug else logging.INFO)
    else:
        # 禁用所有日志
        logging.getLogger().setLevel(logging.CRITICAL + 1)
    
    # 记录总开始时间
    total_start_time = time.time()
    
    # 记录各个步骤的时间
    step_times = {
        'file_search': 0,
        'db_creation': 0,
        'data_processing': 0,
        'report_generation': 0
    }
    
    # 步骤1: 查找Excel文件
    search_start = time.time()
    excel_files = find_excel_files(directory, keyword)
    step_times['file_search'] = time.time() - search_start
    logging.info(f"Step 1 - File search completed in {step_times['file_search']:.2f} seconds")
    
    # 步骤2: 创建数据库（确保表结构存在）
    db_start = time.time()
    
    # 如果需要覆盖旧数据库，先删除旧文件
    if overwrite_db:
        if os.path.exists(db_name):
            os.remove(db_name)
            logging.info(f"Deleted old database file: {db_name}")
    
    conn = create_database(db_name)
    conn.close()
    step_times['db_creation'] = time.time() - db_start
    logging.info(f"Step 2 - Database creation completed in {step_times['db_creation']:.2f} seconds")
    
    # 收集文件处理结果
    file_processing_results = []
    
    # 步骤3: 处理Excel文件（同时提取关键数据）
    processing_start = time.time()
    if excel_files:
        if use_parallel:
            # 并行处理Excel文件
            logging.info(f"Step 3 - Starting parallel processing of {len(excel_files)} files...")
            
            # 使用进程池并行处理文件，默认使用CPU核心数
            with ProcessPoolExecutor(max_workers=max_workers) as executor:
                # 提交所有文件处理任务
                future_to_file = {executor.submit(process_single_file, file_path, db_name): file_path for file_path in excel_files}
                
                # 获取处理结果
                for future in as_completed(future_to_file):
                    file_path = future_to_file[future]
                    try:
                        result = future.result()
                        file_processing_results.append(result)
                    except Exception as e:
                        logging.error(f"Error processing file {file_path} in parallel: {str(e)}")
                        # 添加失败结果
                        file_processing_results.append({
                            'file_path': file_path,
                            'file_name': os.path.basename(file_path),
                            'processing_time': 0,
                            'success': False,
                            'error': str(e)
                        })
            
            logging.info(f"Step 3 - Parallel processing completed for all files")
        else:
            # 串行处理Excel文件
            logging.info(f"Step 3 - Starting serial processing of {len(excel_files)} files...")
            
            for file_path in excel_files:
                try:
                    result = process_single_file(file_path, db_name)
                    file_processing_results.append(result)
                except Exception as e:
                    logging.error(f"Error processing file {file_path} in serial: {str(e)}")
                    # 添加失败结果
                    file_processing_results.append({
                        'file_path': file_path,
                        'file_name': os.path.basename(file_path),
                        'processing_time': 0,
                        'success': False,
                        'error': str(e)
                    })
            
            logging.info(f"Step 3 - Serial processing completed for all files")
    step_times['data_processing'] = time.time() - processing_start
    logging.info(f"Step 3 - Data processing completed in {step_times['data_processing']:.2f} seconds")
    
    # 记录总结束时间
    total_end_time = time.time()
    total_time = total_end_time - total_start_time
    
    # 步骤4: 生成并保存简报
    report_start = time.time()
    report_content = generate_report(excel_files, db_name, file_processing_results, report_file, step_times, total_time)
    step_times['report_generation'] = time.time() - report_start
    logging.info(f"Step 4 - Report generation completed in {step_times['report_generation']:.2f} seconds")
    
    # 打印简报到控制台
    logging.info("Process report:")
    for line in report_content:
        logging.info(line)
    
    # 验证总时间计算
    calculated_total = sum(step_times.values())
    logging.info(f"Total time breakdown:")
    logging.info(f"  Step 1 - File search: {step_times['file_search']:.2f}s ({step_times['file_search']/total_time*100:.1f}%)")
    logging.info(f"  Step 2 - Database creation: {step_times['db_creation']:.2f}s ({step_times['db_creation']/total_time*100:.1f}%)")
    logging.info(f"  Step 3 - Data processing: {step_times['data_processing']:.2f}s ({step_times['data_processing']/total_time*100:.1f}%)")
    logging.info(f"  Step 4 - Report generation: {step_times['report_generation']:.2f}s ({step_times['report_generation']/total_time*100:.1f}%)")
    logging.info(f"  Calculated total: {calculated_total:.2f}s, Actual total: {total_time:.2f}s")
    logging.info(f"All operations completed in {total_time:.2f} seconds")

if __name__ == "__main__":
    directory = rf"D:\test_tracker_projects"
    # D:\马晓宇交接\交接文件\交接文件\support
    keyword = 'profile'
    # 默认使用并行处理模式，启用日志
    main(directory, keyword, use_parallel=True, enable_logging=False)