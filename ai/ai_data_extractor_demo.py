import json
import logging
import os
import sqlite3
import time
from typing import List, Dict, Any
from volcenginesdkarkruntime import Ark

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class AIDataExtractor:
    """基于AI的数据提取器"""
    
    def __init__(self, api_key: str = None):
        """初始化AI数据提取器
        
        Args:
            api_key: AI服务的API密钥
        """
        self.api_key = api_key or os.getenv('ARK_API_KEY')
        if not self.api_key:
            logging.warning("未设置ARK_API_KEY环境变量，将使用模拟模式")
    
    def _clean_row_data(self, row_data: Dict[str, Any]) -> Dict[str, Any]:
        """清理行数据中的空值
        
        Args:
            row_data: 原始行数据
            
        Returns:
            清理后的行数据，去除了所有空值
        """
        if not isinstance(row_data, dict):
            return row_data
        
        # 去除空值
        cleaned_data = {}
        for key, value in row_data.items():
            if value is not None and value != '':
                cleaned_data[key] = value
        
        return cleaned_data
    
    def _count_floats_in_row_data(self, row_data: Dict[str, Any]) -> int:
        """计算行数据中的浮点数数量
        
        Args:
            row_data: 行数据
            
        Returns:
            浮点数数量
        """
        if not isinstance(row_data, dict):
            return 0
        
        float_count = 0
        for value in row_data.values():
            # 检查是否为浮点数
            if isinstance(value, float):
                float_count += 1
            # 检查是否为可以转换为浮点数的字符串
            elif isinstance(value, str):
                try:
                    float(value)
                    float_count += 1
                except ValueError:
                    pass
        
        return float_count
        
    def extract_key_data(self, row_data_json: str, row_index: int) -> List[Dict[str, Any]]:
        """使用AI从行数据中提取关键数据
        
        Args:
            row_data_json: 行数据的JSON字符串
            row_index: 行索引
            
        Returns:
            提取的关键数据列表
        """
        try:
            row_data = json.loads(row_data_json)
            
            # 清理行数据中的空值
            row_data = self._clean_row_data(row_data)
            
            # 构建提示词
            prompt = self._build_key_data_prompt(row_data, row_index)
            
            # 调用AI服务
            response = self._call_ai_service(prompt)
            
            # 解析AI响应
            extracted_data = self._parse_ai_response(response)
            
            return extracted_data
            
        except Exception as e:
            logging.error(f"提取关键数据时出错: {str(e)}")
            # 返回模拟数据作为示例
            return self._get_mock_key_data(row_index)
    
    def extract_reaction_data(self, row_data_json: str, row_index: int) -> List[Dict[str, Any]]:
        """使用AI从行数据中提取反力数据
        
        Args:
            row_data_json: 行数据的JSON字符串
            row_index: 行索引
            
        Returns:
            提取的反力数据列表
        """
        try:
            row_data = json.loads(row_data_json)
            
            # 清理行数据中的空值
            row_data = self._clean_row_data(row_data)
            
            # 构建提示词
            prompt = self._build_reaction_data_prompt(row_data, row_index)
            
            # 调用AI服务
            response = self._call_ai_service(prompt)
            
            # 解析AI响应
            extracted_data = self._parse_ai_response(response)
            
            return extracted_data
            
        except Exception as e:
            logging.error(f"提取反力数据时出错: {str(e)}")
            # 返回模拟数据作为示例
            return self._get_mock_reaction_data(row_index)
    
    def extract_design_data(self, row_data_json: str, row_index: int) -> List[Dict[str, Any]]:
        """使用AI从行数据中提取设计数据
        
        Args:
            row_data_json: 行数据的JSON字符串
            row_index: 行索引
            
        Returns:
            提取的设计数据列表
        """
        try:
            row_data = json.loads(row_data_json)
            
            # 清理行数据中的空值
            row_data = self._clean_row_data(row_data)
            
            # 构建提示词
            prompt = self._build_design_data_prompt(row_data, row_index)
            
            # 调用AI服务
            response = self._call_ai_service(prompt)
            
            # 解析AI响应
            extracted_data = self._parse_ai_response(response)
            
            return extracted_data
            
        except Exception as e:
            logging.error(f"提取设计数据时出错: {str(e)}")
            # 返回模拟数据作为示例
            return self._get_mock_design_data(row_index)
    
    def _build_key_data_prompt(self, row_data: Dict[str, Any], row_index: int) -> str:
        """构建关键数据提取的提示词
        
        Args:
            row_data: 行数据
            row_index: 行索引
            
        Returns:
            提示词字符串
        """
        data_sample = json.dumps(row_data, ensure_ascii=False, indent=2)
        
        prompt = f"""你是一个专业的数据提取助手，负责从表格数据中提取关键信息。

                    请从以下行数据中提取项目信息（project_info）相关的关键数据：

                    数据示例：
                    {data_sample}

                    需要提取的项目信息包括：
                    - Project Name
                    - Power
                    - Wind Speed
                    - Snow Load
                    - Design life
                    - Calculation Standard
                    - Return period (yrs)
                    - Slope Combinations
                    - Terrain/Exposure
                    - Module
                    - Ground Clearance
                    - Working Max Angle
                    - Slow Position
                    - Pitch
                    - Configuration
                    - Supply Chain
                    - Profile sections material grade
                    - WTT

                    提取规则：
                    1. 每个提取的数据项必须包含以下字段：
                    - row_index: {row_index}
                    - original_key: 原始数据中的列名
                    - param_category: 固定为 'project_info'
                    - param_name: 上述项目信息的名称
                    - param_value: 提取的参数值（纯数值，不包含单位）
                    - param_unit: 提取的单位（如 km/h, mm, °, MWac, yrs 等）

                    2. 对于格式为 "GC = 1000mm" 的数据，应提取为：
                    - param_name: Ground Clearance
                    - param_value: 1000
                    - param_unit: mm

                    3. 对于包含单位的数值，如 "120 km/h"，应分离数值和单位：
                    - param_value: 120
                    - param_unit: km/h

                    4. 只提取有实际值的数据，忽略空值或无意义的数据。

                    请以JSON格式返回提取的数据列表，确保格式正确，不含任何额外说明。
                    """
        return prompt
    
    def _build_reaction_data_prompt(self, row_data: Dict[str, Any], row_index: int) -> str:
        """构建反力数据提取的提示词
        
        Args:
            row_data: 行数据
            row_index: 行索引
            
        Returns:
            提示词字符串
        """
        data_sample = json.dumps(row_data, ensure_ascii=False, indent=2)
        
        prompt = f"""你是一个专业的数据提取助手，负责从表格数据中提取反力数据。

                    请从以下行数据中提取反力数据（reaction_data）：

                    数据示例：
                    {data_sample}

                    提取规则：
                    1. 反力数据通常包含桩号（Pile No）、节点类型（Node Type）、工况名称（Load Case）和反力值（F2, F3, M1）。

                    2. 每个提取的数据项必须包含以下字段：
                    - row_index: {row_index}
                    - original_key: 原始数据中的列名
                    - param_category: 固定为 'reaction_data'
                    - param_name: 格式为 "Pile[PILE_NO]_Reaction_[REACTION_TYPE]"，如 "Pile1_Reaction_F2"
                    - param_value: 提取的反力值（字符串格式）
                    - param_unit: 单位（kN 或 kN-m）
                    - pile_no: 桩号（字符串格式）
                    - node_type: 节点类型
                    - load_case: 工况名称

                    3. 反力类型及其单位：
                    - F2: kN
                    - F3: kN
                    - M1: kN-m

                    4. 只提取有实际数值的反力数据，忽略空值或无意义的数据。

                    请以JSON格式返回提取的数据列表，确保格式正确，不含任何额外说明。
                    """
        
        return prompt
    
    def _build_design_data_prompt(self, row_data: Dict[str, Any], row_index: int) -> str:
        """构建设计数据提取的提示词
        
        Args:
            row_data: 行数据
            row_index: 行索引
            
        Returns:
            提示词字符串
        """
        data_sample = json.dumps(row_data, ensure_ascii=False, indent=2)
        
        prompt = f"""你是一个专业的数据提取助手，负责从表格数据中提取设计数据。

                    请从以下行数据中提取跟踪器配置（tracker_design）相关的设计数据：

                    数据示例：
                    {data_sample}

                    需要提取的设计数据包括：
                    - TORQUE TUBE SIZE
                    - Drive Unit
                    - Standard/Damper connected part
                    - Total Pile Units
                    - Motor Pile
                    - Reinforced Pile
                    - Damper Pile
                    - Standard Pile
                    - TTU1
                    - TTU2
                    - Purlins

                    提取规则：
                    1. 每个提取的数据项必须包含以下字段：
                    - row_index: {row_index}
                    - original_key: 原始数据中的列名
                    - param_category: 固定为 'tracker_design'
                    - param_name: 格式为 "[REGION]_[PARAM_NAME]"，如 "OUTER_TORQUE TUBE SIZE"
                    - param_value: 提取的参数值
                    - param_unit: 提取的单位（如 mm, inches 等）
                    - region: 区域名称（OUTER, BORDER, INNER）
                    - data_type: 固定为 'Size'

                    2. 对于桩和TTU相关数据，需要区分不同区域（OUTER, BORDER, INNER）的：
                    - Section
                    - Material
                    - Number（对于桩）或 length（对于Purlins）

                    3. 对于其他数据，只需要区分不同区域（OUTER, BORDER, INNER）的基本信息。

                    4. 只提取有实际值的数据，忽略空值或无意义的数据。

                    请以JSON格式返回提取的数据列表，确保格式正确，不含任何额外说明。
                    """
        
        return prompt
    
    def _call_ai_service(self, prompt: str) -> str:
        """调用AI服务
        
        Args:
            prompt: 提示词
            
        Returns:
            AI的响应
        """
        # 记录开始时间
        start_time = time.time()
        
        # 统计token使用情况
        token_stats = {
            'prompt_chars': len(prompt),
            'prompt_tokens': len(prompt) // 4,  # 估算输入token数
            'input_tokens': 0,
            'output_tokens': 0,
            'total_tokens': 0
        }
        
        # 使用火山引擎方舟SDK调用豆包模型
        if self.api_key:
            try:
                
                
                client = Ark(
                    base_url='https://ark.cn-beijing.volces.com/api/v3',
                    api_key=self.api_key,
                )
                
                response = client.responses.create(
                    model="ep-20260129170111-9bmcj",
                    input=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "input_text",
                                    "text": prompt
                                }
                            ]
                        }
                    ],
                    thinking={
                        "type": "disabled"
                    }
                )
                
                # 计算耗时
                elapsed_time = time.time() - start_time
                
                # 解析响应
                logging.info(f"API响应: {response}")
                
                # 提取token使用情况
                if hasattr(response, 'usage'):
                    usage = response.usage
                    if hasattr(usage, 'input_tokens'):
                        token_stats['input_tokens'] = usage.input_tokens
                    if hasattr(usage, 'output_tokens'):
                        token_stats['output_tokens'] = usage.output_tokens
                    if hasattr(usage, 'total_tokens'):
                        token_stats['total_tokens'] = usage.total_tokens
                
                # 生成token使用日志
                self._log_token_usage(token_stats)
                
                # 记录耗时
                logging.info(f"AI服务调用耗时: {elapsed_time:.2f} 秒")
                # 写入到log文件
                self._log_time_statistics("AI Service Call", elapsed_time)
                
                if hasattr(response, 'output') and response.output:
                    for item in response.output:
                        # 处理ResponseOutputMessage类型的响应
                        if hasattr(item, 'content'):
                            for content_item in item.content:
                                if hasattr(content_item, 'text'):
                                    logging.info(f"获取到AI响应: {content_item.text}")
                                    return content_item.text
                        # 处理直接包含text的响应
                        elif hasattr(item, 'text'):
                            logging.info(f"获取到AI响应: {item.text}")
                            return item.text
                elif hasattr(response, 'text'):
                    logging.info(f"获取到AI响应: {response.text}")
                    return response.text
                
                # 出错时返回模拟响应
                logging.warning("未获取到有效响应")
                return "{\"data\": []}"
            except Exception as e:
                # 计算耗时
                elapsed_time = time.time() - start_time
                logging.error(f"调用火山引擎方舟API时出错: {str(e)}")
                logging.info(f"AI服务调用耗时: {elapsed_time:.2f} 秒")
                # 写入到log文件
                self._log_time_statistics("AI Service Call (Error)", elapsed_time)
                # 出错时返回模拟响应
                return "{\"data\": []}"
        else:
            # 计算耗时
            elapsed_time = time.time() - start_time
            # 未设置API密钥，返回模拟响应
            logging.info(f"调用AI服务提取数据... (耗时: {elapsed_time:.2f} 秒)")
            # 写入到log文件
            self._log_time_statistics("AI Service Call (Mock)", elapsed_time)
            return "{\"data\": []}"
    
    def _log_token_usage(self, token_stats: Dict[str, int]) -> None:
        """记录token使用情况
        
        Args:
            token_stats: token使用统计信息
        """
        # 获取当前时间戳（包含毫秒）
        current_time = time.time()
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(current_time))
        milliseconds = int((current_time % 1) * 1000)
        full_timestamp = f"{timestamp}.{milliseconds:03d}"
        
        # 创建token使用日志（使用英文避免编码问题）
        log_message = f"""=== Token Usage Statistics ({full_timestamp}) ===
        Input Characters: {token_stats['prompt_chars']}
        Estimated Input Tokens: {token_stats['prompt_tokens']}
        Actual Input Tokens: {token_stats['input_tokens']}
        Output Tokens: {token_stats['output_tokens']}
        Total Tokens: {token_stats['total_tokens']}
        ======================
        """
                
        # 输出到控制台
        logging.info(log_message)
        
        # 写入log文件
        try:
            with open('token_usage.log', 'a', encoding='utf-8') as f:
                f.write(f"[{full_timestamp}] [{os.path.basename(__file__)}] {log_message}")
        except Exception as e:
            logging.error(f"Error writing token usage log: {str(e)}")
    
    def _log_time_statistics(self, step_name: str, elapsed_time: float) -> None:
        """记录时间统计信息到log文件
        
        Args:
            step_name: 步骤名称
            elapsed_time: 耗时（秒）
        """
        # 获取当前时间戳（包含毫秒）
        current_time = time.time()
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(current_time))
        milliseconds = int((current_time % 1) * 1000)
        full_timestamp = f"{timestamp}.{milliseconds:03d}"
        
        # 创建时间统计日志
        log_message = f"""=== Time Statistics ({full_timestamp}) ===
        Step: {step_name}
        Elapsed Time: {elapsed_time:.3f} seconds
        ======================
        """
        
        # 输出到控制台
        logging.info(log_message)
        
        # 写入log文件
        try:
            with open('token_usage.log', 'a', encoding='utf-8') as f:
                f.write(f"[{full_timestamp}] [{os.path.basename(__file__)}] {log_message}")
        except Exception as e:
            logging.error(f"Error writing time statistics log: {str(e)}")
    
    def _parse_ai_response(self, response: str) -> List[Dict[str, Any]]:
        """解析AI响应
        
        Args:
            response: AI的响应
            
        Returns:
            解析后的数据列表
        """
        try:
            result = json.loads(response)
            # 处理直接返回列表的情况
            if isinstance(result, list):
                logging.info(f"直接返回列表: {len(result)} 项数据")
                return result
            # 处理包含data字段的情况
            elif isinstance(result, dict):
                data = result.get('data', [])
                logging.info(f"从data字段获取: {len(data)} 项数据")
                return data
            else:
                logging.warning(f"未知响应格式: {type(result)}")
                return []
        except Exception as e:
            logging.error(f"解析AI响应时出错: {str(e)}")
            return []
    
    def _get_mock_key_data(self, row_index: int) -> List[Dict[str, Any]]:
        """获取模拟关键数据
        
        Args:
            row_index: 行索引
            
        Returns:
            模拟数据列表
        """
        return [
            {
                'row_index': row_index,
                'original_key': 'Column1',
                'param_category': 'project_info',
                'param_name': 'Project Name',
                'param_value': 'Demo Project',
                'param_unit': ''
            },
            {
                'row_index': row_index,
                'original_key': 'Column2',
                'param_category': 'project_info',
                'param_name': 'Power',
                'param_value': '100',
                'param_unit': 'MWac'
            },
            {
                'row_index': row_index,
                'original_key': 'Column3',
                'param_category': 'project_info',
                'param_name': 'Wind Speed',
                'param_value': '120',
                'param_unit': 'km/h'
            }
        ]
    
    def _get_mock_reaction_data(self, row_index: int) -> List[Dict[str, Any]]:
        """获取模拟反力数据
        
        Args:
            row_index: 行索引
            
        Returns:
            模拟数据列表
        """
        return [
            {
                'row_index': row_index,
                'original_key': 'Column1',
                'param_category': 'reaction_data',
                'param_name': 'Pile1_Reaction_F2',
                'param_value': '123.45',
                'param_unit': 'kN',
                'pile_no': '1',
                'node_type': 'Motor Pile',
                'load_case': 'Wind Load (100km/h)'
            },
            {
                'row_index': row_index,
                'original_key': 'Column1',
                'param_category': 'reaction_data',
                'param_name': 'Pile1_Reaction_F3',
                'param_value': '67.89',
                'param_unit': 'kN',
                'pile_no': '1',
                'node_type': 'Motor Pile',
                'load_case': 'Wind Load (100km/h)'
            }
        ]
    
    def _get_mock_design_data(self, row_index: int) -> List[Dict[str, Any]]:
        """获取模拟设计数据
        
        Args:
            row_index: 行索引
            
        Returns:
            模拟数据列表
        """
        return [
            {
                'row_index': row_index,
                'original_key': 'Column1',
                'param_category': 'tracker_design',
                'param_name': 'OUTER_TORQUE TUBE SIZE',
                'param_value': '150x5',
                'param_unit': 'mm',
                'region': 'OUTER',
                'data_type': 'Size'
            },
            {
                'row_index': row_index,
                'original_key': 'Column2',
                'param_category': 'tracker_design',
                'param_name': 'BORDER_TORQUE TUBE SIZE',
                'param_value': '120x4',
                'param_unit': 'mm',
                'region': 'BORDER',
                'data_type': 'Size'
            }
        ]
    
    def _init_database(self, db_path: str) -> sqlite3.Connection:
        """初始化数据库（每次都会覆盖旧数据库）
        
        Args:
            db_path: 数据库文件路径
            
        Returns:
            数据库连接
        """
        # 删除旧的数据库文件（如果存在）
        if os.path.exists(db_path):
            os.remove(db_path)
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 创建与 excel_data.db 结构一致的表
        cursor.execute('''
        CREATE TABLE excel_key_data (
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
        return conn
    
    def save_to_database(self, data_list: List[Dict[str, Any]], db_path: str = 'extracted_data.db') -> bool:
        """保存提取的数据到数据库
        
        Args:
            data_list: 提取的数据列表
            db_path: 数据库文件路径
            
        Returns:
            是否保存成功
        """
        # 记录开始时间
        start_time = time.time()
        
        try:
            # 初始化数据库
            conn = self._init_database(db_path)
            cursor = conn.cursor()
            
            # 保存所有数据到与 excel_data.db 结构一致的表中
            for data in data_list:
                cursor.execute('''
                INSERT INTO excel_key_data (project_id, file_path, file_name, file_modified_time, file_created_time, sheet_name, row_index, row_data, is_valid, original_key, param_category, param_name, param_value, param_unit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data.get('project_id', ''),  # 使用原始数据中的project_id
                    data.get('file_path', ''),  # 使用原始数据中的file_path
                    data.get('file_name', ''),  # 使用原始数据中的file_name
                    data.get('file_modified_time', ''),  # 使用原始数据中的file_modified_time
                    data.get('file_created_time', ''),  # 使用原始数据中的file_created_time
                    data.get('sheet_name', ''),  # 使用原始数据中的sheet_name
                    data.get('row_index', 0),
                    json.dumps(data.get('row_data', {}), ensure_ascii=False),
                    True,  # is_valid
                    data.get('original_key', ''),
                    data.get('param_category', ''),
                    data.get('param_name', ''),
                    data.get('param_value', ''),
                    data.get('param_unit', '')
                ))
            
            conn.commit()
            conn.close()
            
            # 计算耗时
            elapsed_time = time.time() - start_time
            
            logging.info(f"成功保存 {len(data_list)} 项数据到数据库: {db_path} (耗时: {elapsed_time:.2f} 秒)")
            # 写入到log文件
            self._log_time_statistics("Database Save", elapsed_time)
            return True
            
        except Exception as e:
            # 计算耗时
            elapsed_time = time.time() - start_time
            logging.error(f"保存数据到数据库时出错: {str(e)} (耗时: {elapsed_time:.2f} 秒)")
            # 打印详细的错误信息
            import traceback
            logging.error(f"详细错误信息: {traceback.format_exc()}")
            # 写入到log文件
            self._log_time_statistics("Database Save (Error)", elapsed_time)
            return False
    
    def import_from_database(self, db_path: str = 'excel_data.db', start_id: int = 1, end_id: int = 10) -> List[Dict[str, Any]]:
        """从数据库导入数据
        
        Args:
            db_path: 数据库文件路径
            start_id: 起始ID
            end_id: 结束ID
            
        Returns:
            导入的数据列表
        """
        # 记录开始时间
        start_time = time.time()
        
        try:
            # 连接数据库
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # 查询指定ID范围的数据，包含所有必要字段
            cursor.execute('''
            SELECT id, project_id, file_path, file_name, file_modified_time, file_created_time, sheet_name, row_index, row_data 
            FROM excel_key_data 
            WHERE id >= ? AND id <= ? AND row_data IS NOT NULL
            ORDER BY id
            ''', (start_id, end_id))
            
            rows = cursor.fetchall()
            conn.close()
            
            # 解析数据
            imported_data = []
            for id, project_id, file_path, file_name, file_modified_time, file_created_time, sheet_name, row_index, row_data_json in rows:
                try:
                    row_data = json.loads(row_data_json)
                    imported_data.append({
                        'id': id,
                        'project_id': project_id,
                        'file_path': file_path,
                        'file_name': file_name,
                        'file_modified_time': file_modified_time,
                        'file_created_time': file_created_time,
                        'sheet_name': sheet_name,
                        'row_index': row_index,
                        'row_data': row_data
                    })
                except Exception as e:
                    logging.error(f"解析行数据时出错 (ID: {id}): {str(e)}")
                    continue
            
            # 计算耗时
            elapsed_time = time.time() - start_time
            
            logging.info(f"成功从数据库导入 {len(imported_data)} 条数据 (ID范围: {start_id}-{end_id}) (耗时: {elapsed_time:.2f} 秒)")
            # 写入到log文件
            self._log_time_statistics("Database Import", elapsed_time)
            return imported_data
            
        except Exception as e:
            # 计算耗时
            elapsed_time = time.time() - start_time
            logging.error(f"从数据库导入数据时出错: {str(e)} (耗时: {elapsed_time:.2f} 秒)")
            # 写入到log文件
            self._log_time_statistics("Database Import (Error)", elapsed_time)
            return []
    
    def process_batch_data(self, imported_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量处理导入的数据
        
        Args:
            imported_data: 导入的数据列表
            
        Returns:
            处理后的数据列表
        """
        # 记录开始时间
        start_time = time.time()
        
        try:
            # 清理每一行数据中的空值
            cleaned_imported_data = []
            for item in imported_data:
                if 'row_data' in item:
                    item['row_data'] = self._clean_row_data(item['row_data'])
                cleaned_imported_data.append(item)
            
            # 构建批量提示词
            prompt = self._build_batch_prompt(cleaned_imported_data)
            
            # 调用AI服务
            response = self._call_ai_service(prompt)
            # print(response)
            # 解析AI响应
            extracted_data = self._parse_ai_response(response)
            
            # 构建 row_index 到完整原始数据的映射
            row_data_map = {item['row_index']: item for item in cleaned_imported_data}
            
            # 将原始数据关联到提取的数据中
            for item in extracted_data:
                row_index = item.get('row_index')
                if row_index in row_data_map:
                    original_data = row_data_map[row_index]
                    # 保留原始数据中的所有字段
                    for key, value in original_data.items():
                        if key not in item:
                            item[key] = value
            
            # 计算耗时
            elapsed_time = time.time() - start_time
            
            logging.info(f"成功处理 {len(imported_data)} 条数据，提取 {len(extracted_data)} 项结果 (耗时: {elapsed_time:.2f} 秒)")
            # 写入到log文件
            self._log_time_statistics("Batch Processing", elapsed_time)
            return extracted_data
            
        except Exception as e:
            # 计算耗时
            elapsed_time = time.time() - start_time
            logging.error(f"批量处理数据时出错: {str(e)} (耗时: {elapsed_time:.2f} 秒)")
            # 写入到log文件
            self._log_time_statistics("Batch Processing (Error)", elapsed_time)
            return []
    
    def _build_batch_prompt(self, imported_data: List[Dict[str, Any]]) -> str:
        """构建批量处理的提示词
        
        Args:
            imported_data: 导入的数据列表
            
        Returns:
            提示词字符串
        """
        # 构建数据示例
        data_samples = []
        for item in imported_data:
            data_sample = {
                'id': item['id'],
                'row_index': item['row_index'],
                'row_data': item['row_data']
            }
            data_samples.append(data_sample)
        
        data_sample_str = json.dumps(data_samples, ensure_ascii=False, indent=2)
        
        # 检查每行数据中的浮点数数量，决定使用哪个prompt
        has_reaction_data = False
        for item in imported_data:
            if 'row_data' in item:
                float_count = self._count_floats_in_row_data(item['row_data'])
                if float_count >= 3:
                    has_reaction_data = True
                    break
        
        if has_reaction_data:
            # 使用反力数据提取的prompt
            prompt = f"""你是一个专业的数据提取助手，负责从表格数据中提取反力数据。

                请从以下多行数据中提取反力数据（reaction_data）：

                数据示例：
                {data_sample_str}

                提取规则：
                1. 反力数据通常包含桩号（Pile No）、节点类型（Node Type）、工况名称（Load Case）和反力值（F2, F3, M1）。

                2. 每个提取的数据项必须包含以下字段：
                - row_index: 对应数据中的row_index
                - original_key: 原始数据中的列名
                - param_category: 固定为 'reaction_data'
                - param_name: 格式为 "Pile[PILE_NO]_Reaction_[REACTION_TYPE]"，如 "Pile1_Reaction_F2"
                - param_value: 提取的反力值（字符串格式）
                - param_unit: 单位（kN 或 kN-m）
                - pile_no: 桩号（字符串格式）
                - node_type: 节点类型
                - load_case: 工况名称

                3. 反力类型及其单位：
                - F2: kN
                - F3: kN
                - M1: kN-m

                4. 只提取有实际数值的反力数据，忽略空值或无意义的数据。

                5. 请为每一行数据分别提取相关信息，确保row_index与原始数据对应。

                请以JSON格式返回提取的数据列表，确保格式正确，不含任何额外说明。
                """
        else:
            # 默认使用项目信息提取的prompt
            prompt = f"""你是一个专业的数据提取助手，负责从表格数据中提取关键信息。

                请从以下多行数据中提取项目信息（project_info）相关的关键数据：

                数据示例：
                {data_sample_str}

                需要提取的项目信息包括：
                - Project Name
                - Power
                - Wind Speed
                - Snow Load
                - Design life
                - Calculation Standard
                - Return period (yrs)
                - Slope Combinations
                - Terrain/Exposure
                - Module
                - Ground Clearance
                - Working Max Angle
                - Slow Position
                - Pitch
                - Configuration
                - Supply Chain
                - Profile sections material grade
                - WTT

                提取规则：
                1. 每个提取的数据项必须包含以下字段：
                - row_index: 对应数据中的row_index
                - original_key: 原始数据中的列名
                - param_category: 固定为 'project_info'
                - param_name: 上述项目信息的名称
                - param_value: 提取的参数值（纯数值，不包含单位）
                - param_unit: 提取的单位（如 km/h, mm, °, MWac, yrs 等）

                2. 对于格式为 "GC = 1000mm" 的数据，应提取为：
                - param_name: Ground Clearance
                - param_value: 1000
                - param_unit: mm

                3. 对于包含单位的数值，如 "120 km/h"，应分离数值和单位：
                - param_value: 120
                - param_unit: km/h

                4. 只提取有实际值的数据，忽略空值或无意义的数据。

                5. 请为每一行数据分别提取相关信息，确保row_index与原始数据对应。

                请以JSON格式返回提取的数据列表，确保格式正确，不含任何额外说明。
                """
                        
        return prompt

# 测试代码
if __name__ == "__main__":
    # 临时设置API密钥（仅用于测试）
    os.environ['ARK_API_KEY'] = 'b88edfc8-b121-4035-bcd4-8d923668c1c1'
    
    # 初始化AI数据提取器
    extractor = AIDataExtractor()
    
    # 测试1: 从数据库导入数据
    print("=== 测试从数据库导入数据 ===")
    imported_data = extractor.import_from_database('excel_data.db', start_id = 0, 
                                                                    end_id   = 18)
    print(f"成功导入 {len(imported_data)} 条数据")
    
    # 测试2: 批量处理导入的数据
    if imported_data:
        print("\n=== 测试批量处理数据 ===")
        batch_results = extractor.process_batch_data(imported_data)
        print(f"批量处理结果: {len(batch_results)} 项数据")
        for item in batch_results:
            print(json.dumps(item, ensure_ascii=False))
        
        # 保存批量处理结果到数据库
        if batch_results:
            success = extractor.save_to_database(batch_results, 'batch_results.db')
            print(f"保存批量处理结果到数据库: {'成功' if success else '失败'}")
    
    # # 测试3: 传统单条数据处理（保留原有功能）
    # print("\n=== 测试传统单条数据处理 ===")
    # # 创建测试数据
    # test_row_data = {
    #     "Column1": "Demo Project",
    #     "Column2": "100 MWac",
    #     "Column3": "120 km/h",
    #     "Column4": "GC = 1000mm",
    #     "Column5": "Working Max Angle: 60°",
    #     "Column6": "Slow Position: 30°",
    #     "Column7": "Pitch: 6000mm"
    # }
    
    # test_row_data_json = json.dumps(test_row_data, ensure_ascii=False)
    
    # # 测试提取关键数据
    # key_data = extractor.extract_key_data(test_row_data_json, 0)
    # for item in key_data:
    #     print(json.dumps(item, ensure_ascii=False))
    
    # # 保存关键数据到数据库
    # if key_data:
    #     success = extractor.save_to_database(key_data, 'extracted_data.db')
    #     print(f"保存关键数据到数据库: {'成功' if success else '失败'}")
    
    # 验证数据库保存结果
    print("\n=== 验证数据库保存结果 ===")
    try:
        # 检查batch_results.db（不初始化，避免删除数据）
        conn = sqlite3.connect('batch_results.db')
        cursor = conn.cursor()
        
        # 检查与 excel_data.db 结构一致的数据表
        cursor.execute('SELECT COUNT(*) FROM excel_key_data')
        batch_count = cursor.fetchone()[0]
        print(f"批量处理结果表数据量: {batch_count}")
        
        # 显示最新的几条记录
        if batch_count > 0:
            print("\nexcel_key_data 表的最新 3 条记录:")
            cursor.execute('SELECT * FROM excel_key_data ORDER BY id DESC LIMIT 3')
            rows = cursor.fetchall()
            # 获取列名
            column_names = [description[0] for description in cursor.description]
            print(f"列名: {column_names}")
            for row in rows:
                print(row)
        
        conn.close()
        
        # 检查extracted_data.db（不初始化，避免删除数据）
        conn = sqlite3.connect('extracted_data.db')
        cursor = conn.cursor()
        
        # 检查与 excel_data.db 结构一致的数据表
        cursor.execute('SELECT COUNT(*) FROM excel_key_data')
        count = cursor.fetchone()[0]
        print(f"\n单条处理结果表数据量: {count}")
        
        conn.close()
        
    except Exception as e:
        print(f"验证数据库时出错: {str(e)}")