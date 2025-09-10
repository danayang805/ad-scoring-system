#!/usr/bin/env python3
"""
广告素材评分系统 - 生产环境部署脚本
"""

from ad_scoring_app import app
import os

if __name__ == '__main__':
    # 生产环境配置
    app.config['DEBUG'] = False
    app.config['ENV'] = 'production'
    
    # 获取端口配置
    port = int(os.environ.get('PORT', 8888))
    
    print("=" * 60)
    print("🚀 广告素材评分系统 - 生产环境")
    print("=" * 60)
    print("📊 系统功能:")
    print("  1. 上传衡量标准文档")
    print("  2. 上传广告素材")
    print("  3. 智能分析素材")
    print("  4. 查看评分结果")
    print("=" * 60)
    print(f"🌐 服务端口: {port}")
    print("🔒 生产模式: 已启用")
    print("=" * 60)
    
    # 启动生产服务器
    app.run(
        debug=False,
        host='0.0.0.0',
        port=port,
        threaded=True
    )