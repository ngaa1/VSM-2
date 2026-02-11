"""
AI处理层 (AI Processing Layer)

包含基于AI的数据提取功能
"""

try:
    from ai.ai_data_extractor_demo import AIDataExtractor
    __all__ = ['AIDataExtractor']
except ImportError:
    __all__ = []
