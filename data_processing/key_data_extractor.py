import json
import pandas as pd
import logging
from difflib import SequenceMatcher

def extract_key_data_from_row(row_data_json, row_index):
    """从单行列数据中提取关键数据"""
    key_data_list = []
    
    try:
        row_data = json.loads(row_data_json)
        
        # 提取Project Info部分的关键数据
        project_info_mapping = {
            'Project Name': 'project_info',
            'Power': 'project_info',
            'Wind Speed': 'project_info',
            'Snow Load': 'project_info',
            'Design life': 'project_info',
            'Calculation Standard': 'project_info',
            'Return period (yrs)': 'project_info',
            'Slope Combinations': 'project_info',
            'Terrain/Exposure': 'project_info',
            'Module': 'project_info',
            'Ground Clearance': 'project_info',
            'Working Max Angle': 'project_info',
            'Slow Position': 'project_info',
            'Pitch': 'project_info',
            'Configuration': 'project_info',
            'Supply Chain': 'project_info',
            'Profile sections material grade': 'project_info',
            'WTT': 'project_info'
        }
        
        # 提取Tracker Configuration部分的关键数据
        tracker_config_mapping = {
            'TORQUE TUBE SIZE': 'tracker_config',
            'Drive Unit': 'tracker_config',
            'Standard/Damper connected part': 'tracker_config',
            'Total Pile Units': 'tracker_config',
            'Motor Pile': 'tracker_config',
            'Reinforced Pile': 'tracker_config',
            'Damper Pile': 'tracker_config',
            'Standard Pile': 'tracker_config',
            'TTU1': 'tracker_config',
            'TTU2': 'tracker_config',
            'Purlins': 'tracker_config'
        }
        
        # 定义设计数据参数列表，这些参数由 extract_design_from_row 函数专门处理
        design_parameters = [
            'TORQUE TUBE SIZE',
            'Drive Unit',
            'Standard/Damper connected part',
            'Total Pile Units',
            'Motor Pile',
            'Reinforced Pile',
            'Damper Pile',
            'Standard Pile',
            'TTU1',
            'TTU2',
            'Purlins'
        ]
        
        # 合并所有映射
        all_mappings = {**project_info_mapping, **tracker_config_mapping}
        
        # 将所有列按照列名中的数字索引进行排序，确保按照Excel表格中的实际顺序处理
        def get_col_index(col_name):
            """从列名中提取数字索引"""
            if isinstance(col_name, str):
                # 处理 "Unnamed: X" 格式的列名
                if 'Unnamed: ' in col_name:
                    try:
                        return int(col_name.split('Unnamed: ')[1])
                    except ValueError:
                        return -1
                # 处理包含 "_" 的列名
                if '_' in col_name:
                    try:
                        return int(col_name.split('_')[-1])
                    except ValueError:
                        return -1
                # 处理 "CALCULATION RESULTS" 列，给它一个较低的索引
                if 'CALCULATION RESULTS' in col_name:
                    return 1
            return -1
        
        # 排序后的列名列表
        sorted_columns = sorted(row_data.items(), key=lambda x: get_col_index(x[0]))
        
        # 遍历排序后的列，寻找参数名和对应的参数值
        for i in range(len(sorted_columns)):
            col_name, value = sorted_columns[i]
            
            if pd.notnull(value) and isinstance(value, str):
                value = value.strip()
                
                # 检查是否是参数名，并且排除掉由 extract_design_from_row 函数专门处理的设计参数
                if value in all_mappings and value not in design_parameters:
                    param_name = value
                    param_category = all_mappings[param_name]
                    
                    # 查找参数值：下一列的值就是该参数的参数值
                    if i + 1 < len(sorted_columns):
                        next_col_name, param_value = sorted_columns[i + 1]
                        
                        if pd.notnull(param_value):
                            param_value_str = str(param_value).strip()
                            
                            # 提取单位
                            param_unit = ''
                            if isinstance(param_value_str, str):
                                # 处理带单位的数值
                                if 'km/h' in param_value_str:
                                    param_unit = 'km/h'
                                    param_value_str = param_value_str.replace('km/h', '').strip()
                                elif 'mm' in param_value_str:
                                    param_unit = 'mm'
                                    param_value_str = param_value_str.replace('mm', '').strip()
                                elif '°' in param_value_str:
                                    param_unit = '°'
                                    param_value_str = param_value_str.replace('°', '').strip()
                                elif 'MWac' in param_value_str:
                                    param_unit = 'MWac'
                                    param_value_str = param_value_str.replace('MWac', '').strip()
                                elif 'yrs' in param_value_str:
                                    param_unit = 'yrs'
                                    param_value_str = param_value_str.replace('yrs', '').strip()
                                elif 'kg' in param_value_str:
                                    param_unit = 'kg'
                                    param_value_str = param_value_str.replace('kg', '').strip()
                                elif 'm/s' in param_value_str:
                                    param_unit = 'm/s'
                                    param_value_str = param_value_str.replace('m/s', '').strip()
                                elif 'kN' in param_value_str:
                                    param_unit = 'kN'
                                    param_value_str = param_value_str.replace('kN', '').strip()
                                elif 'kPa' in param_value_str:
                                    param_unit = 'kPa'
                                    param_value_str = param_value_str.replace('kPa', '').strip()
                            
                            key_data_list.append({
                                'row_index': row_index,
                                'original_key': col_name,
                                'param_category': param_category,
                                'param_name': param_name,
                                'param_value': param_value_str,
                                'param_unit': param_unit
                            })
                    
                    # 特殊处理Ground Clearance格式：GC = 1000mm
                    elif 'GC =' in value:
                        param_name = 'Ground Clearance'
                        param_category = 'project_info'
                        param_value_str = value.strip()
                        
                        param_unit = ''
                        if 'mm' in param_value_str:
                            param_unit = 'mm'
                            param_value_str = param_value_str.replace('GC =', '').replace('mm', '').strip()
                        
                        key_data_list.append({
                            'row_index': row_index,
                            'original_key': col_name,
                            'param_category': param_category,
                            'param_name': param_name,
                            'param_value': param_value_str,
                            'param_unit': param_unit
                        })
                    
                    # 特殊处理Working Max Angle格式：60°
                    elif 'Working Max Angle' in value:
                        param_name = 'Working Max Angle'
                        param_category = 'project_info'
                        param_value_str = value.split(':')[-1].strip() if ':' in value else value.strip()
                        
                        param_unit = ''
                        if '°' in param_value_str:
                            param_unit = '°'
                            param_value_str = param_value_str.replace('°', '').strip()
                        
                        key_data_list.append({
                            'row_index': row_index,
                            'original_key': col_name,
                            'param_category': param_category,
                            'param_name': param_name,
                            'param_value': param_value_str,
                            'param_unit': param_unit
                        })
                    
                    # 特殊处理Slow Position格式：30°
                    elif 'Slow Position' in value:
                        param_name = 'Slow Position'
                        param_category = 'project_info'
                        param_value_str = value.split(':')[-1].strip() if ':' in value else value.strip()
                        
                        param_unit = ''
                        if '°' in param_value_str:
                            param_unit = '°'
                            param_value_str = param_value_str.replace('°', '').strip()
                        
                        key_data_list.append({
                            'row_index': row_index,
                            'original_key': col_name,
                            'param_category': param_category,
                            'param_name': param_name,
                            'param_value': param_value_str,
                            'param_unit': param_unit
                        })
                    
                    # 特殊处理Pitch格式：6000mm
                    elif 'Pitch' in value and len(value) > 5:  # 避免匹配单独的Pitch
                        param_name = 'Pitch'
                        param_category = 'project_info'
                        param_value_str = value.split(':')[-1].strip() if ':' in value else value.strip()
                        
                        param_unit = ''
                        if 'mm' in param_value_str:
                            param_unit = 'mm'
                            param_value_str = param_value_str.replace('mm', '').strip()
                        
                        key_data_list.append({
                            'row_index': row_index,
                            'original_key': col_name,
                            'param_category': param_category,
                            'param_name': param_name,
                            'param_value': param_value_str,
                            'param_unit': param_unit
                        })
    
    except Exception as e:
        logging.error(f"Error extracting key data from row: {str(e)}")
    
    return key_data_list

def extract_reaction_from_row(row_data_json, row_index):
    """从单行列数据中提取反力数据"""
    reaction_data_list = []
    
    try:
        row_data = json.loads(row_data_json)
        
        # 将所有列按照列名中的数字索引进行排序，确保按照Excel表格中的实际顺序处理
        def get_col_index(col_name):
            """从列名中提取数字索引"""
            if isinstance(col_name, str):
                if 'Unnamed: ' in col_name:
                    try:
                        return int(col_name.split('Unnamed: ')[1])
                    except ValueError:
                        return -1
                # 处理类似 "1P84 - N-S 5% + E-W 5%" 的列名
                return -1
            return -1
        
        # 排序后的列名列表
        sorted_columns = sorted(row_data.items(), key=lambda x: get_col_index(x[0]))
        
        # 存储已处理的反力数据，用于去重
        processed_data = set()
        
        # 识别真正的桩号列：通常是前几列中的正整数值
        # 遍历前5列，寻找可能的桩号列
        pile_no = None
        node_type = None
        pile_column_index = -1
        
        for i in range(min(5, len(sorted_columns))):
            col_name, value = sorted_columns[i]
            # 桩号应该是正整数，且下一列应该是节点类型（字符串）
            is_positive_integer = False
            if isinstance(value, int) and value > 0:
                is_positive_integer = True
            elif isinstance(value, float) and value > 0 and value.is_integer():
                is_positive_integer = True
                
            if is_positive_integer and i + 1 < len(sorted_columns):
                next_col_name, next_value = sorted_columns[i + 1]
                if isinstance(next_value, str):
                    pile_no = str(int(value))
                    node_type = next_value.strip().replace('\n', ' ')
                    pile_column_index = i
                    break
        
        # 如果找到了有效的桩号和节点类型，开始提取反力数据
        if pile_no and node_type:
            # 遍历所有列，寻找工况名称和反力数据
            for i in range(len(sorted_columns)):
                col_name, value = sorted_columns[i]
                
                # 检查是否是工况名称（字符串，包含括号和数字）
                if isinstance(value, str) and ('(' in value and ')' in value):
                    load_case_name = value.strip()
                    
                    # 检查是否有后续的反力数据列（至少3列）
                    if i + 3 < len(sorted_columns):
                        # 反力类型和单位映射
                        reaction_types = [('F2', 'kN'), ('F3', 'kN'), ('M1', 'kN-m')]
                        
                        # 提取连续的三列反力数据
                        for k in range(3):
                            reaction_col_name, reaction_value = sorted_columns[i + 1 + k]
                            if isinstance(reaction_value, (int, float)):
                                reaction_type, unit = reaction_types[k]
                                param_value = str(reaction_value)
                                
                                # 创建唯一标识符，用于去重
                                unique_key = f"{pile_no}_{node_type}_{load_case_name}_{reaction_type}_{param_value}"
                                
                                if unique_key not in processed_data:
                                    processed_data.add(unique_key)
                                    reaction_data_list.append({
                                        'row_index': row_index,
                                        'original_key': sorted_columns[pile_column_index][0],
                                        'param_category': 'reaction_data',
                                        'param_name': f'Pile{pile_no}_Reaction_{reaction_type}',
                                        'param_value': param_value,
                                        'param_unit': unit,
                                        'pile_no': pile_no,
                                        'node_type': node_type,
                                        'load_case': load_case_name
                                    })
        
        # 额外处理：检查是否有以工况名称开头的列（如 "1P84 - N-S 5% + E-W 5%"）
        for i, (col_name, value) in enumerate(sorted_columns):
            is_positive_integer = False
            if isinstance(value, int) and value > 0:
                is_positive_integer = True
            elif isinstance(value, float) and value > 0 and value.is_integer():
                is_positive_integer = True
                
            if isinstance(col_name, str) and ' - ' in col_name and is_positive_integer:
                # 这是一个工况名称列，值为桩号
                load_case_pile_no = str(int(value))
                
                # 获取节点类型（下一列的值）
                load_case_node_type = ""
                if i + 1 < len(sorted_columns):
                    next_col_name, next_value = sorted_columns[i + 1]
                    if isinstance(next_value, str):
                        load_case_node_type = next_value.strip().replace('\n', ' ')
                
                # 工况名称就是列名
                load_case_name = col_name
                
                # 检查是否有后续的反力数据列
                if i + 4 < len(sorted_columns):
                    # 提取反力值：F2, F3, M1
                    reaction_types = [('F2', 'kN'), ('F3', 'kN'), ('M1', 'kN-m')]
                    
                    for k in range(3):
                        if i + 3 + k < len(sorted_columns):
                            reaction_col_name, reaction_value = sorted_columns[i + 3 + k]
                            if isinstance(reaction_value, (int, float)):
                                reaction_type, unit = reaction_types[k]
                                param_value = str(reaction_value)
                                
                                # 创建唯一标识符，用于去重
                                unique_key = f"{load_case_pile_no}_{load_case_node_type}_{load_case_name}_{reaction_type}_{param_value}"
                                
                                if unique_key not in processed_data:
                                    processed_data.add(unique_key)
                                    reaction_data_list.append({
                                        'row_index': row_index,
                                        'original_key': col_name,
                                        'param_category': 'reaction_data',
                                        'param_name': f'Pile{load_case_pile_no}_Reaction_{reaction_type}',
                                        'param_value': param_value,
                                        'param_unit': unit,
                                        'pile_no': load_case_pile_no,
                                        'node_type': load_case_node_type,
                                        'load_case': load_case_name
                                    })
    
    except Exception as e:
        logging.error(f"Error extracting reaction data from row: {str(e)}")
    
    return reaction_data_list


def extract_design_from_row(row_data_json, row_index):
    """从单行列数据中提取设计数据，处理Tracker Configuration中的复杂表格结构"""
    design_data_list = []
    
    try:
        row_data = json.loads(row_data_json)
        
        # 将所有列按照列名中的数字索引进行排序，确保按照Excel表格中的实际顺序处理
        def get_col_index(col_name):
            """从列名中提取数字索引"""
            if isinstance(col_name, str):
                # 处理 "Unnamed: X" 格式的列名
                if 'Unnamed: ' in col_name:
                    try:
                        return int(col_name.split('Unnamed: ')[1])
                    except ValueError:
                        return -1
                # 处理 "CALCULATION RESULTS" 列，给它一个较低的索引
                if 'CALCULATION RESULTS' in col_name:
                    return 1
                # 处理其他列名，提取数字部分
                import re
                match = re.search(r'\d+', col_name)
                if match:
                    return int(match.group())
            return -1
        
        # 排序后的列名列表
        sorted_columns = sorted(row_data.items(), key=lambda x: get_col_index(x[0]))
        
        # 定义设计数据参数列表
        design_parameters = [
            {'name': 'TORQUE TUBE SIZE', 'threshold': 0.9},
            {'name': 'Drive Unit', 'threshold': 0.9},
            {'name': 'Standard/Damper connected part', 'threshold': 0.9},
            {'name': 'Total Pile Units', 'threshold': 0.9},
            {'name': 'Motor Pile', 'threshold': 0.99},
            {'name': 'Reinforced Pile', 'threshold': 0.99},
            {'name': 'Damper Pile', 'threshold': 0.99},
            {'name': 'Standard Pile', 'threshold': 0.99},
            {'name': 'TTU1', 'threshold': 0.99},
            {'name': 'TTU2', 'threshold': 0.99},
            {'name': 'Purlins', 'threshold': 0.99}
        ]
        
        # 存储已处理的参数类型，用于去重
        processed_param_types = set()
        
        # 遍历排序后的列，寻找参数名
        for i in range(len(sorted_columns)):
            col_name, value = sorted_columns[i]
            
            if pd.notnull(value) and isinstance(value, str):
                param_name = value.strip()
                
                # 特殊处理 "Total Pile Units =" 格式
                if 'Total Pile Units =' in param_name:
                    param_name = 'Total Pile Units'
                
                # 检查是否是我们需要的设计参数（使用模糊匹配）
                matched_param = None
                for param in design_parameters:
                    similarity = SequenceMatcher(None, param_name.lower(), param['name'].lower()).ratio()
                    if similarity >= param['threshold']:
                        matched_param = param
                        break
                
                if matched_param:
                    param_category = 'tracker_design'
                    param_name = matched_param['name']
                    
                    # 生成唯一键，用于去重（基于参数类型）
                    if param_name in processed_param_types:
                        continue
                    processed_param_types.add(param_name)

                    # 查找所有后续可能的参数值 - 跳过描述性文本，寻找实际的参数值
                    values_found = []
                    
                    for j in range(i + 1, len(sorted_columns)):
                        data_col_name, data_value = sorted_columns[j]
                        
                        if pd.notnull(data_value):
                            # 提取参数值和单位
                            param_value_str = str(data_value).strip()
                            param_unit = ''
                            
                            # 跳过描述性文本
                            if isinstance(data_value, str):
                                # 跳过 "Selected the size of tube" 和包含 "Slewing_Drive" 的文本
                                if ('Selected the size of tube' in data_value or 'Slewing_Drive' in data_value):
                                    continue
                                # 跳过 "Size" 标签，因为它后面的值才是我们需要的
                                if data_value.strip() == 'Size':
                                    continue
                                if data_value.strip() == 'Total Pile Units =':
                                    continue
                                if data_value.strip() == 'OUTER' \
                                or data_value.strip() == 'Border' \
                                or data_value.strip() == 'Inner':
                                    continue
                            # 检查是否是有效的参数值
                            is_valid_value = False
                            
                            # 对于 Drive Unit，只保留包含 "inch" 或 "寸" 的值
                            if param_name == 'Drive Unit':
                                if isinstance(param_value_str, str) and ('inch' in param_value_str.lower() or '寸' in param_value_str):
                                    is_valid_value = True
                            # 对于其他参数，保留所有非空值
                            else:
                                is_valid_value = bool(param_value_str)
                            
                            if is_valid_value:
                                # 处理单位
                                if isinstance(param_value_str, str):
                                    if 'mm' in param_value_str:
                                        param_unit = 'mm'
                                        param_value_str = param_value_str.replace('mm', '').strip()
                                    elif '°' in param_value_str:
                                        param_unit = '°'
                                        param_value_str = param_value_str.replace('°', '').strip()
                                    elif 'inches' in param_value_str:
                                        param_unit = 'inches'
                                        param_value_str = param_value_str.replace('inches', '').strip()
                                        # 处理类似 "7-j (7 inches)" 的格式
                                        if '(' in param_value_str:
                                            param_value_str = param_value_str.split('(')[0].strip()
                                    elif 'kN' in param_value_str:
                                        param_unit = 'kN'
                                        param_value_str = param_value_str.replace('kN', '').strip()
                                    elif 'kg' in param_value_str:
                                        param_unit = 'kg'
                                        param_value_str = param_value_str.replace('kg', '').strip()
                                    elif 'm' in param_value_str:
                                        param_unit = 'm'
                                        param_value_str = param_value_str.replace('m', '').strip()
                                    elif 'UNITS' in param_value_str:
                                        param_unit = 'UNITS'
                                        param_value_str = param_value_str.replace('UNITS', '').strip()
                                    elif 'LENGTH' in param_value_str:
                                        param_unit = 'LENGTH'
                                        param_value_str = param_value_str.replace('LENGTH', '').strip()
                                
                                # 只添加非空值
                                if param_value_str:
                                    values_found.append({
                                        'value': param_value_str,
                                        'unit': param_unit
                                    })
                    
                    # 如果找到了参数值，为每个值生成一条记录
                    if values_found:
                        # 定义数据区域名称，对应不同的参数值
                        
                        if param_name == 'Motor Pile' or param_name == 'Reinforced Pile' or param_name == 'Damper Pile' or param_name == 'Standard Pile':
                            data_regions = ['OUTER - Section', 'OUTER - Material', 'OUTER - Number', 
                                            'BORDER - Section', 'BORDER - Material', 'BORDER - Number',
                                            'INNER - Section', 'INNER - Material', 'INNER - Number']
            
                        elif param_name == 'TTU1' or param_name == 'TTU2':
                            data_regions = ['OUTER - Section', 'OUTER - Material', 'OUTER - Number', 
                                            'BORDER - Section', 'BORDER - Material', 'BORDER - Number',
                                            'INNER - Section', 'INNER - Material', 'INNER - Number']
                        
                        elif param_name == 'Purlins':
                            data_regions = ['OUTER - Section', 'OUTER - Material', 'OUTER - length', 
                                            'BORDER - Section', 'BORDER - Material', 'BORDER - length',
                                            'INNER - Section', 'INNER - Material', 'INNER - length']
                        
                        else:
                            data_regions = ['OUTER', 'BORDER', 'INNER']
                        
                        # 限制只处理前3个值，对应 OUTER、BORDER、INNER
                        for idx, value_info in enumerate(values_found[:3]):
                            # 确定对应的区域名称
                            region_name = data_regions[idx] if idx < len(data_regions) else f'Region_{idx}'
                            
                            # 创建设计数据条目
                            design_data_list.append({
                                'row_index': row_index,
                                'original_key': col_name,
                                'param_category': param_category,
                                'param_name': f"{region_name}_{param_name}",
                                'param_value': value_info['value'],
                                'param_unit': value_info['unit'],
                                'region': region_name,
                                'data_type': 'Size'
                            })
    
    except Exception as e:
        logging.error(f"Error extracting design data from row: {str(e)}")
    
    return design_data_list
