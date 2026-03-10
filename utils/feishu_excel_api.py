"""
飞书Excel表格API封装 (飞表API)
用于从飞书Excel表格中读取数据和查询配置时间
"""

import requests
import json
import logging
import time
from datetime import datetime
from .keyword_extractor import KeywordExtractor

logger = logging.getLogger(__name__)

class FeishuExcelAPI:
    """飞书Excel表格API封装类"""
    
    def __init__(self, app_id, app_secret):
        self.app_id = app_id
        self.app_secret = app_secret
        self.access_token = None
        self.token_expire_time = 0
        self.keyword_extractor = KeywordExtractor()
        
    def get_access_token(self):
        """获取飞书访问令牌"""
        # 检查令牌是否过期（有效期2小时）
        current_time = time.time()
        if self.access_token and current_time < self.token_expire_time:
            return self.access_token
            
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        headers = {"Content-Type": "application/json"}
        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=5)
            response.raise_for_status()
            result = response.json()
            
            if result.get("code") == 0:
                self.access_token = result["tenant_access_token"]
                self.token_expire_time = current_time + 7200 - 300  # 2小时减去5分钟缓冲
                logger.info(f"获取飞书访问令牌成功，有效期至: {datetime.fromtimestamp(self.token_expire_time)}")
                return self.access_token
            else:
                logger.error(f"获取飞书访问令牌失败: {result}")
                raise Exception(f"获取飞书访问令牌失败: {result}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"获取飞书访问令牌网络错误: {e}")
            raise Exception(f"获取飞书访问令牌网络错误: {e}")
            
    def fetch_excel_data(self, spreadsheet_token, sheet_id, range_name):
        """
        从飞书Excel表格读取数据
        
        参数:
            spreadsheet_token: Excel表格的Token
            sheet_id: sheet名称或ID
            range_name: 数据范围，如"A:C"表示A到C列
        """
        token = self.get_access_token()
        url = f"https://open.feishu.cn/open-apis/sheets/v2/spreadsheets/{spreadsheet_token}/values/{sheet_id}!{range_name}"
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get("code") == 0:
                data = result.get("data", {}).get("valueRange", {}).get("values", [])
                logger.info(f"从Excel表格读取到 {len(data)} 行数据")
                return data
            else:
                logger.error(f"读取Excel表格失败: {result}")
                raise Exception(f"读取Excel表格失败: {result}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"读取Excel表格网络错误: {e}")
            raise Exception(f"读取Excel表格网络错误: {e}")
            
    def search_config_time(self, requirement_title, spreadsheet_token, sheet_id, range_name="A:C", threshold=0.3):
        """
        根据需求标题查找配置时间
        
        参数:
            requirement_title: 需求标题
            spreadsheet_token: Excel表格Token
            sheet_id: sheet名称
            range_name: 数据范围
            threshold: 关键词匹配阈值
        """
        try:
            # 1. 提取需求标题的关键词
            requirement_keywords = self.keyword_extractor.extract_keywords(requirement_title)
            logger.debug(f"需求标题关键词: {requirement_keywords}")
            
            # 2. 从Excel读取数据
            excel_data = self.fetch_excel_data(spreadsheet_token, sheet_id, range_name)
            
            if not excel_data:
                return None, "Excel表格为空"
                
            # 3. 遍历Excel数据，查找最佳匹配
            best_match = None
            best_score = 0
            
            for i, row in enumerate(excel_data):
                if len(row) < 2:  # 至少需要两列：标题和配置时间
                    continue
                    
                excel_title = str(row[0]) if row[0] else ""
                config_time = str(row[1]) if len(row) > 1 else ""
                
                if not excel_title.strip():
                    continue
                    
                # 4. 提取Excel标题的关键词
                excel_keywords = self.keyword_extractor.extract_keywords(excel_title)
                
                # 5. 计算关键词匹配度
                similarity = self.keyword_extractor.calculate_similarity(
                    requirement_keywords, excel_keywords
                )
                
                logger.debug(f"行 {i+1}: Excel标题='{excel_title}', 相似度={similarity:.3f}")
                
                # 6. 更新最佳匹配
                if similarity >= threshold and similarity > best_score:
                    best_score = similarity
                    best_match = {
                        "excel_title": excel_title,
                        "config_time": config_time,
                        "similarity": similarity,
                        "row_index": i + 1
                    }
            
            # 7. 返回结果
            if best_match:
                logger.info(f"找到最佳匹配: {best_match['excel_title']}, 配置时间: {best_match['config_time']}, 相似度: {best_match['similarity']:.3f}")
                return best_match["config_time"], None
            else:
                logger.info(f"未找到匹配项，最佳相似度: {best_score:.3f}")
                return None, "未找到匹配的配置时间"
                
        except Exception as e:
            logger.error(f"查询配置时间失败: {e}")
            return None, str(e)
            
    def validate_excel_access(self, spreadsheet_token, sheet_id="Sheet1"):
        """验证对Excel表格的访问权限"""
        try:
            token = self.get_access_token()
            url = f"https://open.feishu.cn/open-apis/sheets/v2/spreadsheets/{spreadsheet_token}/metainfo"
            
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(url, headers=headers, timeout=5)
            response.raise_for_status()
            result = response.json()
            
            if result.get("code") == 0:
                sheets = result.get("data", {}).get("sheets", [])
                sheet_names = [sheet.get("title") for sheet in sheets]
                logger.info(f"表格访问验证成功，包含的sheet: {sheet_names}")
                return True, sheet_names
            else:
                logger.error(f"表格访问验证失败: {result}")
                return False, f"验证失败: {result.get('msg', '未知错误')}"
                
        except Exception as e:
            logger.error(f"表格访问验证异常: {e}")
            return False, str(e)