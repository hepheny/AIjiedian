"""
飞书AI节点配置时间查询服务 - Excel表格版本
提供Webhook接口，用于飞书项目AI节点查询配置时间
"""

from flask import Flask, request, jsonify
import json
import logging
import time
from datetime import datetime
import config
from utils.feishu_excel_api import FeishuExcelAPI

# 配置日志
logging.basicConfig(
    level=logging.DEBUG if config.DEBUG_MODE else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)

# 初始化飞书Excel API
feishu_api = FeishuExcelAPI(config.APP_ID, config.APP_SECRET)

@app.route('/')
def index():
    """首页，显示服务状态"""
    return jsonify({
        "service": "飞书AI节点配置时间查询服务",
        "version": "1.0.0",
        "status": "运行中",
        "data_source": "飞书Excel表格",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/webhook', methods=['GET'])
def verify_webhook():
    """
    飞书Webhook验证端点
    飞书在配置Webhook时会发送GET请求进行挑战验证
    """
    challenge = request.args.get('challenge')
    if challenge:
        logger.info(f"收到Webhook验证请求，challenge: {challenge}")
        return jsonify({"challenge": challenge})
    else:
        logger.warning("收到验证请求但缺少challenge参数")
        return jsonify({"error": "Missing challenge parameter"}), 400

@app.route('/webhook', methods=['POST'])
def handle_webhook():
    """
    处理飞书AI节点触发的Webhook请求
    飞书会在工作流转到AI节点时调用此接口
    """
    start_time = time.time()
    
    try:
        # 解析请求数据
        data = request.json
        if not data:
            logger.error("收到空的请求数据")
            return jsonify({
                "success": False,
                "error": "Empty request body"
            }), 400
        
        logger.debug(f"收到Webhook请求: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        # 检查是否为飞书AI节点事件
        event = data.get("event", {})
        event_type = event.get("type")
        
        if event_type != "ai_node_triggered":
            logger.warning(f"收到非AI节点事件: {event_type}")
            return jsonify({
                "success": False,
                "error": f"Unsupported event type: {event_type}"
            }), 400
        
        # 获取需求标题（从事件数据中提取）
        # 根据飞书项目AI节点的实际数据结构进行调整
        requirement_title = event.get("requirement_title")
        
        # 如果事件中没有直接提供，尝试从其他字段提取
        if not requirement_title:
            # 尝试从常见的字段中提取
            requirement_title = (
                event.get("title") or 
                event.get("name") or 
                event.get("subject") or 
                "未知需求"
            )
        
        logger.info(f"处理需求查询: {requirement_title}")
        
        # 查询配置时间
        config_time, error_msg = feishu_api.search_config_time(
            requirement_title=requirement_title,
            spreadsheet_token=config.SPREADSHEET_TOKEN,
            sheet_id=config.SHEET_ID,
            range_name=config.DATA_RANGE,
            threshold=config.KEYWORD_THRESHOLD
        )
        
        # 计算处理时间
        processing_time = time.time() - start_time
        
        # 检查是否超时（飞书要求3秒内响应）
        if processing_time > config.WEBHOOK_TIMEOUT:
            logger.warning(f"处理时间过长: {processing_time:.2f}秒")
        
        # 返回结果
        if config_time:
            logger.info(f"查询成功: {requirement_title} -> {config_time}, 耗时: {processing_time:.3f}秒")
            return jsonify({
                "success": True,
                "data": {
                    "requirement_title": requirement_title,
                    "config_time": config_time,
                    "processing_time": f"{processing_time:.3f}秒",
                    "matched_by": "关键词匹配"
                }
            })
        else:
            logger.info(f"查询未找到匹配: {requirement_title}, 错误: {error_msg}, 耗时: {processing_time:.3f}秒")
            return jsonify({
                "success": False,
                "error": error_msg or "未找到匹配的配置时间",
                "data": {
                    "requirement_title": requirement_title,
                    "processing_time": f"{processing_time:.3f}秒"
                }
            })
            
    except Exception as e:
        logger.error(f"处理Webhook请求异常: {e}", exc_info=True)
        processing_time = time.time() - start_time
        
        return jsonify({
            "success": False,
            "error": f"服务器内部错误: {str(e)}",
            "processing_time": f"{processing_time:.3f}秒"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    try:
        # 测试飞书API连接
        success, message = feishu_api.validate_excel_access(
            config.SPREADSHEET_TOKEN,
            config.SHEET_ID
        )
        
        return jsonify({
            "status": "healthy" if success else "unhealthy",
            "feishu_connection": "connected" if success else "disconnected",
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/test', methods=['POST'])
def test_query():
    """测试查询接口（用于手动测试）"""
    data = request.json or {}
    requirement_title = data.get("requirement_title", "测试需求标题")
    
    logger.info(f"测试查询: {requirement_title}")
    
    try:
        config_time, error_msg = feishu_api.search_config_time(
            requirement_title=requirement_title,
            spreadsheet_token=config.SPREADSHEET_TOKEN,
            sheet_id=config.SHEET_ID,
            range_name=config.DATA_RANGE,
            threshold=config.KEYWORD_THRESHOLD
        )
        
        if config_time:
            return jsonify({
                "success": True,
                "data": {
                    "requirement_title": requirement_title,
                    "config_time": config_time,
                    "message": "查询成功"
                }
            })
        else:
            return jsonify({
                "success": False,
                "error": error_msg,
                "data": {
                    "requirement_title": requirement_title
                }
            })
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"测试查询失败: {str(e)}"
        }), 500

if __name__ == '__main__':
    # 本地运行（开发环境）
    app.run(host='0.0.0.0', port=3000, debug=config.DEBUG_MODE)