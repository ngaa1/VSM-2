import sqlite3
import logging
import pandas as pd


def generate_report(excel_files, db_name, file_processing_results=None, report_file='process_report.txt', step_times=None, total_time=None):
    """生成数据处理简报并保存"""
    logging.info(f"Generating process report...")
    
    # 计算总条目数据数量和项目数量
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # 获取总记录数
    cursor.execute('SELECT COUNT(*) FROM excel_key_data')
    total_records = cursor.fetchone()[0]
    
    # 获取有效记录数
    cursor.execute('SELECT COUNT(*) FROM excel_key_data WHERE is_valid = 1')
    valid_records = cursor.fetchone()[0]
    
    # 获取唯一项目数
    cursor.execute('SELECT COUNT(DISTINCT project_id) FROM excel_key_data')
    total_projects = cursor.fetchone()[0]
    
    conn.close()
    
    # 计算干净数据比例
    clean_data_ratio = (valid_records / total_records * 100) if total_records > 0 else 0
    
    # 计算总处理时间
    total_processing_time = 0
    if total_time is not None:
        # 优先使用传入的总时间，这是最准确的计算结果
        total_processing_time = total_time
    elif step_times:
        # 否则使用所有步骤的时间总和
        total_processing_time = sum(step_times.values())
    elif file_processing_results:
        # 如果没有步骤时间，才使用文件处理时间之和（串行模式下准确）
        total_processing_time = sum(result['processing_time'] for result in file_processing_results)
    
    # 生成简报内容
    report_content = []
    report_content.append("=" * 80)
    report_content.append("Excel Data Processing Report")
    report_content.append("=" * 80)
    report_content.append(f"Date: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_content.append(f"Total Excel files processed: {len(excel_files)}")
    report_content.append(f"Total projects created: {total_projects}")
    report_content.append(f"Total records saved: {total_records}")
    report_content.append(f"Valid records: {valid_records}")
    report_content.append(f"Clean data ratio: {clean_data_ratio:.2f}%")
    
    # 添加总处理时间
    report_content.append(f"Total processing time: {total_processing_time:.2f} seconds")
    
    # 添加步骤时间明细（如果有）
    if step_times:
        report_content.append("")
        report_content.append("Step-by-Step Time Breakdown:")
        report_content.append("-" * 80)
        
        # 计算总步骤时间
        total_step_time = sum(step_times.values())
        
        # 步骤时间明细
        step_details = {
            'file_search': '1. File Search',
            'db_creation': '2. Database Creation',
            'data_processing': '3. Data Processing',
            'report_generation': '4. Report Generation'
        }
        
        for step_key, step_name in step_details.items():
            step_time = step_times.get(step_key, 0)
            percentage = (step_time / total_step_time * 100) if total_step_time > 0 else 0
            report_content.append(f"{step_name}: {step_time:.2f} seconds ({percentage:.1f}%)")
    
    # 添加文件处理结果和统计信息
    report_content.append("")
    report_content.append("Files processed:")
    report_content.append("-" * 80)
    
    # 计算汇总统计
    total_files_total_count = 0
    total_files_valid_count = 0
    total_files_valid_no_key_count = 0
    total_files_extracted_key_count = 0
    
    if file_processing_results:
        for i, result in enumerate(file_processing_results, 1):
            status = "✓" if result['success'] else "✗"
            error_msg = f" [ERROR: {result['error']}]" if not result['success'] else ""
            
            report_content.append(f"{i}. {result['file_path']} - {result['processing_time']:.2f} seconds {status}{error_msg}")
            
            if result['success']:
                # 计算单个文件的统计比例
                total_count = result['total_count']
                valid_count = result['valid_count']
                valid_no_key_count = result['valid_no_key_count']
                extracted_key_count = result['extracted_key_count']
                
                # 累计汇总统计
                total_files_total_count += total_count
                total_files_valid_count += valid_count
                total_files_valid_no_key_count += valid_no_key_count
                total_files_extracted_key_count += extracted_key_count
                
                # 计算比例
                valid_no_key_ratio_valid = (valid_no_key_count / valid_count * 100) if valid_count > 0 else 0
                valid_no_key_ratio_total = (valid_no_key_count / total_count * 100) if total_count > 0 else 0
                
                # 添加单个文件的统计信息
                report_content.append(f"   Total rows: {total_count}, Valid rows: {valid_count}")
                report_content.append(f"   Extracted key data items: {extracted_key_count}")
                report_content.append(f"   Valid rows without key data: {valid_no_key_count}")
                report_content.append(f"   - Ratio to valid rows: {valid_no_key_ratio_valid:.2f}%")
                report_content.append(f"   - Ratio to total rows: {valid_no_key_ratio_total:.2f}%")
    else:
        for i, file_path in enumerate(excel_files, 1):
            report_content.append(f"{i}. {file_path}")
    
    # 添加汇总统计信息
    if total_files_total_count > 0:
        report_content.append("")
        report_content.append("Summary Statistics:")
        report_content.append("-" * 80)
        report_content.append(f"Total rows across all files: {total_files_total_count}")
        report_content.append(f"Total valid rows across all files: {total_files_valid_count}")
        report_content.append(f"Total valid rows without key data: {total_files_valid_no_key_count}")
        report_content.append(f"Total extracted key data items: {total_files_extracted_key_count}")
        
        # 计算汇总比例
        summary_valid_no_key_ratio_valid = (total_files_valid_no_key_count / total_files_valid_count * 100) if total_files_valid_count > 0 else 0
        summary_valid_no_key_ratio_total = (total_files_valid_no_key_count / total_files_total_count * 100) if total_files_total_count > 0 else 0
        
        report_content.append(f"Summary ratio of valid rows without key data to valid rows: {summary_valid_no_key_ratio_valid:.2f}%")
        report_content.append(f"Summary ratio of valid rows without key data to total rows: {summary_valid_no_key_ratio_total:.2f}%")
    
    report_content.append("=" * 80)
    
    # 保存简报
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_content))
    
    logging.info(f"Report saved to: {report_file}")
    return report_content
