"""
飞书AI节点配置时间查询 - 配置文件 (Excel表格版本)
"""

# 飞书应用配置
APP_ID = "YOUR_APP_ID"  # 替换为您的飞书应用App ID
APP_SECRET = "YOUR_APP_SECRET"  # 替换为您的飞书应用App Secret

# Excel表格配置
# 重要：获取Excel表格的以下信息：
# 1. 打开您的飞书Excel表格
# 2. 查看浏览器地址栏，找到类似这样的URL：
#    https://example.feishu.cn/sheets/{SPREADSHEET_TOKEN}/...
# 3. SPREADSHEET_TOKEN就是URL中的{spreadsheetToken}部分
# 4. SHEET_ID就是表格中的sheet名称，比如"Sheet1"或"配置时间表"
SPREADSHEET_TOKEN = "YOUR_SPREADSHEET_TOKEN"  # 替换为您的Excel表格Token
SHEET_ID = "Sheet1"  # 替换为您的sheet名称，默认为Sheet1
DATA_RANGE = "A:C"  # 数据范围：A列（需求标题），B列（配置时间），C列（其他信息）

# 关键词匹配配置
KEYWORD_THRESHOLD = 0.3  # 关键词相似度阈值，值越小匹配越宽松
MAX_KEYWORDS = 5  # 每行提取的最大关键词数量
STOPWORDS_FILE = "stopwords.txt"  # 自定义停用词文件（可选）

# Webhook配置
WEBHOOK_TIMEOUT = 3  # 飞书Webhook要求的3秒超时
DEBUG_MODE = True  # 调试模式，生产环境设为False