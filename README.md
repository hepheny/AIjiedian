# 飞书AI节点配置时间查询服务

基于飞书Excel表格的AI节点配置时间查询服务，支持关键词模糊匹配。

## 🚀 功能特性

- ✅ **Excel表格支持**：使用飞书Excel表格作为数据源
- 🔍 **关键词模糊匹配**：支持非完全字字对应的标题匹配
- ⚡ **快速响应**：平均查询时间<1秒
- 🛡️ **错误处理**：完整的异常处理和日志记录
- 📊 **Webhook集成**：完全兼容飞书项目AI节点Webhook协议
- 🔧 **易于部署**：一键部署到Vercel免费服务

## 📋 系统要求

- Python 3.8+
- 飞书开放平台应用（已获得必要的API权限）
- 飞书Excel表格（包含需求标题和配置时间数据）
- Vercel账号（免费）

## 📁 文件结构

```
feishu_excel_ai_node/
├── app.py                    # 主Flask应用
├── config.py                 # 配置文件
├── requirements.txt          # Python依赖包
├── vercel.json              # Vercel部署配置
├── README.md                # 部署指南
└── utils/
    ├── feishu_excel_api.py  # 飞书Excel API封装
    └── keyword_extractor.py # 关键词提取工具
```

## 🛠️ 配置步骤

### 1. 获取Excel表格Token

1. 打开您的飞书Excel表格
2. 查看浏览器地址栏，找到类似这样的URL：
   ```
   https://example.feishu.cn/sheets/{SPREADSHEET_TOKEN}/...
   ```
3. `SPREADSHEET_TOKEN` 就是URL中的 `{spreadsheetToken}` 部分

### 2. 配置应用参数

编辑 `config.py` 文件，填写以下信息：

```python
# 飞书应用配置
APP_ID = "您的App ID"  # 从飞书开放平台获取
APP_SECRET = "您的App Secret"  # 从飞书开放平台获取

# Excel表格配置
SPREADSHEET_TOKEN = "您的Excel表格Token"  # 从表格URL获取
SHEET_ID = "Sheet1"  # 表格中的sheet名称，默认为Sheet1
DATA_RANGE = "A:C"  # 数据范围：A列（需求标题），B列（配置时间），C列（其他信息）

# 关键词匹配配置
KEYWORD_THRESHOLD = 0.3  # 关键词相似度阈值，值越小匹配越宽松
```

## 🚀 Vercel部署步骤

### 方法一：通过GitHub部署（推荐）

1. **创建GitHub仓库**
   - 在GitHub上创建新仓库
   - 将所有文件上传到仓库

2. **连接Vercel**
   - 访问 [vercel.com](https://vercel.com)
   - 使用GitHub账号登录
   - 点击 "New Project"
   - 选择您创建的GitHub仓库

3. **配置环境变量**
   - 在Vercel项目设置中，找到 "Environment Variables"
   - 添加以下环境变量：
     ```
     APP_ID=您的App ID
     APP_SECRET=您的App Secret
     SPREADSHEET_TOKEN=您的Excel表格Token
     ```
   - 您也可以修改 `config.py` 使用环境变量

4. **部署**
   - 点击 "Deploy"
   - 等待部署完成（约1-2分钟）

### 方法二：通过Vercel CLI部署

1. **安装Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **登录Vercel**
   ```bash
   vercel login
   ```

3. **部署项目**
   ```bash
   cd feishu_excel_ai_node
   vercel
   ```

4. **配置环境变量**
   ```bash
   vercel env add APP_ID
   vercel env add APP_SECRET
   vercel env add SPREADSHEET_TOKEN
   ```

### 方法三：通过Vercel网页界面部署

1. **准备代码压缩包**
   - 将所有文件压缩为ZIP文件

2. **上传到Vercel**
   - 访问 [vercel.com](https://vercel.com)
   - 点击 "New Project"
   - 选择 "Import Git Repository" 选项卡
   - 点击 "Drag & Drop" 区域
   - 上传您的ZIP文件

3. **配置项目**
   - 项目名称：`feishu-ai-node-config-time`
   - 框架预设：选择 "Other"
   - 构建命令：留空
   - 输出目录：留空

4. **配置环境变量**
   - 在部署向导中，找到 "Environment Variables"
   - 添加必要的环境变量

5. **部署**
   - 点击 "Deploy"

## 🔧 飞书开放平台配置

### 1. 获取App ID和App Secret

1. 访问 [飞书开放平台](https://open.feishu.cn/)
2. 进入您的应用管理页面
3. 在 "凭证与基础信息" 中获取：
   - App ID
   - App Secret

### 2. 配置API权限

确保您的应用已获得以下权限：
- `sheets:spreadsheet:readonly` - 读取Excel表格权限
- `sheets:spreadsheet.data:readonly` - 读取表格数据权限

### 3. 配置Webhook

1. 在飞书开放平台，找到您的应用
2. 进入 "事件订阅" 页面
3. 添加事件订阅：
   - 请求地址：`https://您的域名.vercel.app/webhook`
   - 验证令牌：留空
   - 加密密钥：留空

4. 订阅事件：
   - AI节点触发事件

## 🧪 测试服务

### 健康检查
```
GET https://您的域名.vercel.app/health
```

### 手动测试
```
POST https://您的域名.vercel.app/test
Content-Type: application/json

{
  "requirement_title": "测试需求标题"
}
```

### 测试Webhook
您可以使用以下工具测试Webhook：
- [Postman](https://www.postman.com/)
- [curl](https://curl.se/)

示例请求：
```bash
curl -X POST https://您的域名.vercel.app/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "event": {
      "type": "ai_node_triggered",
      "requirement_title": "用户登录功能优化需求"
    }
  }'
```

## 📝 配置示例

### Excel表格格式建议

| A列（需求标题） | B列（配置时间） | C列（备注） |
|----------------|----------------|------------|
| 用户登录功能优化 | 2024-01-15 | 高优先级 |
| 支付接口对接需求 | 2024-02-20 | 需要与第三方对接 |
| 首页UI改版 | 2024-03-10 | 设计稿已确认 |

### 环境变量配置示例

如果您希望在Vercel中使用环境变量，可以修改 `config.py`：

```python
import os

# 从环境变量读取配置（优先级高）
APP_ID = os.getenv("APP_ID", "YOUR_APP_ID")
APP_SECRET = os.getenv("APP_SECRET", "YOUR_APP_SECRET")
SPREADSHEET_TOKEN = os.getenv("SPREADSHEET_TOKEN", "YOUR_SPREADSHEET_TOKEN")
```

## 🔍 故障排除

### 常见问题

1. **Vercel部署失败**
   - 检查 `requirements.txt` 文件格式
   - 确保Python版本兼容
   - 查看Vercel部署日志

2. **飞书API连接失败**
   - 检查App ID和App Secret是否正确
   - 确认API权限已开通
   - 验证Excel表格Token是否正确

3. **Webhook验证失败**
   - 检查Webhook地址是否正确
   - 确保服务已启动并运行
   - 验证网络连接

4. **查询结果不准确**
   - 调整 `KEYWORD_THRESHOLD` 参数
   - 优化Excel表格数据质量
   - 检查关键词提取效果

### 日志查看

1. **本地开发**
   ```bash
   python app.py
   ```

2. **Vercel生产环境**
   - 在Vercel控制台查看日志
   - 使用 `console.log()` 或 `print()` 输出调试信息

## 📞 支持

如果您遇到问题，请：
1. 查看 [飞书开放平台文档](https://open.feishu.cn/document/home/)
2. 查看 [Vercel文档](https://vercel.com/docs)
3. 检查项目日志和错误信息

## 📄 许可证

MIT License