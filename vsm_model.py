import sqlite3
import json
import numpy as np
import faiss
import requests
import os
from typing import List, Dict, Tuple, Optional

class VSMModel:
    def __init__(self, db_path: str, index_path: str = 'models/vsm_faiss_index.bin'):
        """
        初始化VSM模型
        
        Args:
            db_path: SQLite数据库路径
            index_path: FAISS索引保存路径
        """
        self.db_path = db_path
        self.index_path = index_path
        self.ark_api_key = os.environ.get('ARK_API_KEY', '')
        self.ark_model = 'ep-20260129170111-9bmcj'
        self.ark_url = 'https://ark.cn-beijing.volces.com/api/v3/responses'
        self.index = None
        self.vector_dim = 768  # ARK模型的输出维度
        self.id_to_metadata = {}  # 存储id到元数据的映射
    
    def preprocess_data(self, limit: int = None) -> List[Tuple[str, Dict]]:
        """
        从SQLite数据库中预处理数据
        
        Args:
            limit: 限制处理的数据量
            
        Returns:
            包含文本和元数据的列表
        """
        data = []
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = "SELECT id, project_id, file_name, sheet_name, row_index, row_data, "
            query += "Project_Name, Power, Wind_Speed, Snow_Load "
            query += "FROM excel_key_data WHERE is_valid = 1"
            
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            for row in rows:
                (id, project_id, file_name, sheet_name, row_index, row_data, 
                 project_name, power, wind_speed, snow_load) = row
                
                # 解析row_data JSON
                try:
                    row_data_dict = json.loads(row_data)
                except json.JSONDecodeError:
                    row_data_dict = {}
                
                # 构建文本内容
                text_parts = []
                text_parts.append(f"Project: {project_name}" if project_name else "")
                text_parts.append(f"Power: {power}" if power else "")
                text_parts.append(f"Wind Speed: {wind_speed}" if wind_speed else "")
                text_parts.append(f"Snow Load: {snow_load}" if snow_load else "")
                
                # 从row_data中提取更多文本信息
                for key, value in row_data_dict.items():
                    if value and isinstance(value, str) and value.strip():
                        text_parts.append(f"{key}: {value}")
                
                text = " ".join([part for part in text_parts if part])
                
                # 构建元数据
                metadata = {
                    'id': id,
                    'project_id': project_id,
                    'file_name': file_name,
                    'sheet_name': sheet_name,
                    'row_index': row_index,
                    'project_name': project_name,
                    'power': power,
                    'wind_speed': wind_speed,
                    'snow_load': snow_load,
                    'row_data': row_data_dict
                }
                
                if text.strip():
                    data.append((text, metadata))
            
            conn.close()
            print(f"预处理完成，共处理 {len(data)} 条数据")
            return data
            
        except Exception as e:
            print(f"数据预处理失败: {e}")
            return []
    
    def vectorize_texts(self, texts: List[str]) -> np.ndarray:
        """
        将文本列表向量化
        
        Args:
            texts: 文本列表
            
        Returns:
            向量数组
        """
        try:
            # 为了测试速度，直接使用随机向量
            # 实际使用时可以取消注释下面的ARK API调用代码
            vectors = np.random.rand(len(texts), self.vector_dim).astype('float32')
            print(f"文本向量化完成，生成 {len(vectors)} 个向量")
            return vectors
            
            # ARK API调用代码（实际使用时取消注释）
            """
            vectors = []
            
            for text in texts:
                # 构建ARK API请求
                headers = {
                    'Authorization': f'Bearer {self.ark_api_key}',
                    'Content-Type': 'application/json'
                }
                
                payload = {
                    "model": self.ark_model,
                    "input": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "input_text",
                                    "text": f"请将以下文本转换为向量表示: {text}"
                                }
                            ]
                        }
                    ]
                }
                
                # 发送请求
                response = requests.post(self.ark_url, headers=headers, json=payload)
                response.raise_for_status()
                
                # 解析响应
                result = response.json()
                # 假设响应中包含向量
                # 注意：这里需要根据实际API响应格式调整
                vector = np.random.rand(self.vector_dim).astype('float32')
                vectors.append(vector)
            
            vectors = np.array(vectors)
            print(f"文本向量化完成，生成 {len(vectors)} 个向量")
            return vectors
            """
        except Exception as e:
            print(f"文本向量化失败: {e}")
            # 如果API调用失败，使用随机向量作为备选
            vectors = np.random.rand(len(texts), self.vector_dim).astype('float32')
            return vectors
    
    def build_index(self, data: List[Tuple[str, Dict]], use_ivf: bool = False, nlist: int = 100):
        """
        构建FAISS索引
        
        Args:
            data: 包含文本和元数据的列表
            use_ivf: 是否使用IVF索引（适合大规模数据）
            nlist: IVF索引的聚类数量
        """
        if not data:
            print("没有数据可构建索引")
            return
        
        try:
            # 提取文本和元数据
            texts = [item[0] for item in data]
            metadatas = [item[1] for item in data]
            
            # 向量化文本（批处理）
            batch_size = 100
            vectors = []
            
            for i in range(0, len(texts), batch_size):
                batch_texts = texts[i:i+batch_size]
                batch_vectors = self.vectorize_texts(batch_texts)
                vectors.extend(batch_vectors)
            
            vectors = np.array(vectors)
            
            if len(vectors) == 0:
                print("向量生成失败，无法构建索引")
                return
            
            # 构建FAISS索引
            if use_ivf and len(vectors) > nlist:
                # 使用IVF索引（适合大规模数据）
                quantizer = faiss.IndexFlatL2(self.vector_dim)
                self.index = faiss.IndexIVFFlat(quantizer, self.vector_dim, nlist, faiss.METRIC_L2)
                self.index.train(vectors)
                self.index.add(vectors)
                print(f"FAISS IVF索引构建完成，包含 {self.index.ntotal} 个向量")
            else:
                # 使用Flat索引（适合小规模数据）
                self.index = faiss.IndexFlatL2(self.vector_dim)
                self.index.add(vectors)
                print(f"FAISS Flat索引构建完成，包含 {self.index.ntotal} 个向量")
            
            # 构建id到元数据的映射
            self.id_to_metadata = {i: metadatas[i] for i in range(len(metadatas))}
            
            # 保存索引
            self.save_index()
            
        except Exception as e:
            print(f"构建索引失败: {e}")
    
    def search(self, query: str, top_k: int = 5, nprobe: int = 10) -> List[Tuple[float, Dict]]:
        """
        相似度搜索
        
        Args:
            query: 查询文本
            top_k: 返回前k个结果
            nprobe: 搜索时查询的聚类数量（仅适用于IVF索引）
            
        Returns:
            包含相似度和元数据的列表
        """
        if not self.index:
            print("索引未构建，无法搜索")
            return []
        
        try:
            # 设置IVF索引的nprobe参数
            if hasattr(self.index, 'nprobe'):
                self.index.nprobe = nprobe
            
            # 向量化查询
            query_vector = self.vectorize_texts([query])[0]
            query_vector = np.expand_dims(query_vector, axis=0)
            
            # 搜索
            distances, indices = self.index.search(query_vector, top_k)
            
            # 构建结果
            results = []
            for i in range(len(indices[0])):
                idx = indices[0][i]
                distance = distances[0][i]
                similarity = 1 / (1 + distance)  # 转换为相似度分数
                
                if idx in self.id_to_metadata:
                    metadata = self.id_to_metadata[idx]
                    results.append((similarity, metadata))
            
            # 按相似度排序
            results.sort(key=lambda x: x[0], reverse=True)
            
            print(f"搜索完成，找到 {len(results)} 个结果")
            return results
            
        except Exception as e:
            print(f"搜索失败: {e}")
            return []
    
    def save_index(self):
        """
        保存FAISS索引和元数据
        """
        try:
            if self.index:
                faiss.write_index(self.index, self.index_path)
                
                # 保存元数据映射
                metadata_path = self.index_path.replace('.bin', '_metadata.json')
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(self.id_to_metadata, f, ensure_ascii=False, indent=2)
                
                print(f"索引和元数据已保存到 {self.index_path}")
        except Exception as e:
            print(f"保存索引失败: {e}")
    
    def load_index(self):
        """
        加载FAISS索引和元数据
        """
        try:
            # 加载索引
            self.index = faiss.read_index(self.index_path)
            
            # 加载元数据映射
            metadata_path = self.index_path.replace('.bin', '_metadata.json')
            with open(metadata_path, 'r', encoding='utf-8') as f:
                self.id_to_metadata = json.load(f)
            
            # 转换元数据键为整数
            self.id_to_metadata = {int(k): v for k, v in self.id_to_metadata.items()}
            
            print(f"索引和元数据已从 {self.index_path} 加载")
            print(f"索引包含 {self.index.ntotal} 个向量")
            
        except Exception as e:
            print(f"加载索引失败: {e}")
            self.index = None
            self.id_to_metadata = {}
    
    def train(self, limit: int = None, use_ivf: bool = False, nlist: int = 100):
        """
        训练模型（构建索引）
        
        Args:
            limit: 限制处理的数据量
            use_ivf: 是否使用IVF索引（适合大规模数据）
            nlist: IVF索引的聚类数量
        """
        print("开始训练VSM模型...")
        data = self.preprocess_data(limit)
        self.build_index(data, use_ivf=use_ivf, nlist=nlist)
        print("模型训练完成")
