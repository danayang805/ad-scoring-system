from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# 确保上传目录存在
for directory in ['uploads/criteria', 'uploads/materials', 'data/criteria', 
                  'data/materials', 'data/analysis', 'templates']:
    os.makedirs(directory, exist_ok=True)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('ad_scoring.html')

@app.route('/api/upload-criteria', methods=['POST'])
def upload_criteria():
    try:
        if 'file' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_id = str(uuid.uuid4())
            file_path = os.path.join('uploads/criteria', f"{file_id}_{filename}")
            file.save(file_path)
            
            # 修正文件路径用于访问
            relative_path = f"criteria/{file_id}_{filename}"
            
            # 保存文件信息
            criteria_info = {
                'id': file_id,
                'filename': filename,
                'original_name': file.filename,
                'upload_time': datetime.now().isoformat(),
                'file_path': relative_path,
                'description': request.form.get('description', '')
            }
            
            with open(f'data/criteria/{file_id}.json', 'w', encoding='utf-8') as f:
                json.dump(criteria_info, f, ensure_ascii=False, indent=2)
            
            return jsonify({
                'success': True,
                'file_id': file_id,
                'filename': filename,
                'message': '衡量标准文档上传成功'
            })
        
        return jsonify({'error': '不支持的文件格式'}), 400
    
    except Exception as e:
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

@app.route('/api/upload-material', methods=['POST'])
def upload_material():
    try:
        if 'file' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_id = str(uuid.uuid4())
            file_path = os.path.join('uploads/materials', f"{file_id}_{filename}")
            file.save(file_path)
            
            # 修正文件路径用于访问
            relative_path = f"materials/{file_id}_{filename}"
            
            # 保存素材信息
            material_info = {
                'id': file_id,
                'filename': filename,
                'original_name': file.filename,
                'upload_time': datetime.now().isoformat(),
                'file_path': relative_path,
                'description': request.form.get('description', ''),
                'type': get_file_type(filename)
            }
            
            with open(f'data/materials/{file_id}.json', 'w', encoding='utf-8') as f:
                json.dump(material_info, f, ensure_ascii=False, indent=2)
            
            return jsonify({
                'success': True,
                'file_id': file_id,
                'filename': filename,
                'type': material_info['type'],
                'message': '广告素材上传成功'
            })
        
        return jsonify({'error': '不支持的文件格式'}), 400
    
    except Exception as e:
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

def get_file_type(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    if ext in ['jpg', 'jpeg', 'png', 'gif']:
        return 'image'
    elif ext in ['mp4', 'avi', 'mov']:
        return 'video'
    elif ext in ['txt', 'doc', 'docx', 'pdf']:
        return 'document'
    else:
        return 'other'

@app.route('/api/get-criteria')
def get_criteria():
    try:
        criteria_list = []
        criteria_dir = 'data/criteria'
        
        if os.path.exists(criteria_dir):
            for filename in os.listdir(criteria_dir):
                if filename.endswith('.json'):
                    with open(os.path.join(criteria_dir, filename), 'r', encoding='utf-8') as f:
                        criteria_info = json.load(f)
                        criteria_list.append(criteria_info)
        
        return jsonify({'criteria': criteria_list})
    
    except Exception as e:
        return jsonify({'error': f'获取衡量标准失败: {str(e)}'}), 500

@app.route('/api/get-materials')
def get_materials():
    try:
        materials_list = []
        materials_dir = 'data/materials'
        
        if os.path.exists(materials_dir):
            for filename in os.listdir(materials_dir):
                if filename.endswith('.json'):
                    with open(os.path.join(materials_dir, filename), 'r', encoding='utf-8') as f:
                        material_info = json.load(f)
                        materials_list.append(material_info)
        
        return jsonify({'materials': materials_list})
    
    except Exception as e:
        return jsonify({'error': f'获取素材列表失败: {str(e)}'}), 500

@app.route('/api/analyze-all-materials', methods=['POST'])
def analyze_all_materials():
    try:
        # 获取所有已上传的标准和素材
        criteria_list = []
        materials_list = []
        
        # 读取标准文档
        criteria_dir = 'data/criteria'
        if os.path.exists(criteria_dir):
            for filename in os.listdir(criteria_dir):
                if filename.endswith('.json'):
                    with open(os.path.join(criteria_dir, filename), 'r', encoding='utf-8') as f:
                        criteria_info = json.load(f)
                        criteria_list.append(criteria_info)
        
        # 读取素材文件
        materials_dir = 'data/materials'
        if os.path.exists(materials_dir):
            for filename in os.listdir(materials_dir):
                if filename.endswith('.json'):
                    with open(os.path.join(materials_dir, filename), 'r', encoding='utf-8') as f:
                        material_info = json.load(f)
                        materials_list.append(material_info)
        
        if not criteria_list:
            return jsonify({'error': '请先上传衡量标准文档'}), 400
            
        if not materials_list:
            return jsonify({'error': '请先上传广告素材'}), 400
        
        # 使用第一个标准文档
        criteria_info = criteria_list[0]
        
        # 读取衡量标准文档内容
        criteria_content = ""
        try:
            criteria_file_path = os.path.join('uploads', criteria_info['file_path'])
            if criteria_info['filename'].lower().endswith('.txt'):
                with open(criteria_file_path, 'r', encoding='utf-8') as f:
                    criteria_content = f.read()
            else:
                criteria_content = "请使用TXT格式的标准文档以获得最佳分析效果"
        except Exception as e:
            criteria_content = f"无法读取标准文档: {str(e)}"
        
        # 分析所有素材
        results = []
        for material_info in materials_list:
            # 基于标准文档内容进行3分制评分
            scores = analyze_with_criteria(criteria_content, material_info)
            
            analysis_result = {
                'id': str(uuid.uuid4()),
                'material_id': material_info['id'],
                'criteria_id': criteria_info['id'],
                'analysis_time': datetime.now().isoformat(),
                'material_name': material_info['original_name'],
                'material_path': material_info['file_path'],
                'material_type': material_info['type'],
                'scores': scores['scores'],
                'overall_score': scores['overall_score'],
                'recommendations': scores['recommendations']
            }
            
            # 保存分析结果
            try:
                with open(f'data/analysis/{analysis_result["id"]}.json', 'w', encoding='utf-8') as f:
                    json.dump(analysis_result, f, ensure_ascii=False, indent=2)
            except Exception as save_error:
                print(f"保存分析结果失败: {save_error}")
            
            results.append(analysis_result)
        
        return jsonify({
            'success': True,
            'results': results,
            'message': f'已完成 {len(results)} 个素材的分析'
        })
    
    except Exception as e:
        print(f"分析错误: {str(e)}")
        return jsonify({'error': f'分析失败: {str(e)}'}), 500

def analyze_with_criteria(criteria_content, material_info):
    """根据衡量标准文档内容对素材进行3分制评分"""
    # 解析标准文档中的评分维度
    dimensions = extract_dimensions_from_criteria(criteria_content)
    
    # 对每个维度进行3分制评分
    scores = {}
    total_score = 0
    
    for dimension in dimensions:
        # 基于素材类型和标准进行评分（1-3分）
        score = evaluate_dimension(dimension, material_info, criteria_content)
        scores[dimension['name']] = {
            'score': score['score'],
            'reason': score['reason'],
            'max_score': 3
        }
        total_score += score['score']
    
    # 如果没有找到具体维度，使用默认维度
    if not dimensions:
        default_dimensions = [
            {'name': '内容质量', 'weight': 1},
            {'name': '创意表现', 'weight': 1},
            {'name': '技术规范', 'weight': 1}
        ]
        
        for dimension in default_dimensions:
            score = evaluate_dimension(dimension, material_info, criteria_content)
            scores[dimension['name']] = {
                'score': score['score'],
                'reason': score['reason'],
                'max_score': 3
            }
            total_score += score['score']
    
    # 计算平均分
    avg_score = total_score / len(scores) if scores else 0
    
    # 生成建议
    recommendations = generate_recommendations(scores, criteria_content)
    
    return {
        'scores': scores,
        'overall_score': round(avg_score, 1),
        'recommendations': recommendations
    }

def extract_dimensions_from_criteria(criteria_content):
    """从标准文档中提取评分维度"""
    dimensions = []
    
    # 常见的评分维度关键词
    dimension_keywords = [
        '创意性', '创意', '创新性',
        '品牌一致性', '品牌', '一致性',
        '目标受众', '受众', '用户',
        '传播效果', '传播', '效果',
        '技术质量', '技术', '质量',
        '内容质量', '内容',
        '视觉效果', '视觉',
        '文案质量', '文案',
        '互动性', '互动',
        '合规性', '合规'
    ]
    
    # 简单的关键词匹配来识别维度
    for keyword in dimension_keywords:
        if keyword in criteria_content:
            dimensions.append({
                'name': keyword,
                'weight': 1
            })
    
    # 去重并限制数量
    unique_dimensions = []
    seen = set()
    for dim in dimensions:
        if dim['name'] not in seen:
            unique_dimensions.append(dim)
            seen.add(dim['name'])
            if len(unique_dimensions) >= 5:  # 最多5个维度
                break
    
    return unique_dimensions

def evaluate_dimension(dimension, material_info, criteria_content):
    """对单个维度进行3分制评分"""
    # 基于素材类型和维度进行评分
    material_type = material_info.get('type', 'other')
    dimension_name = dimension['name']
    
    # 模拟评分逻辑（实际应用中可以集成AI分析）
    base_score = random.choice([1, 2, 3])  # 随机基础分
    
    # 根据维度和素材类型调整评分
    if material_type == 'image':
        if '视觉' in dimension_name or '创意' in dimension_name:
            base_score = min(3, base_score + 1)
    elif material_type == 'video':
        if '传播' in dimension_name or '互动' in dimension_name:
            base_score = min(3, base_score + 1)
    
    # 生成评分理由
    reasons = {
        1: f"在{dimension_name}方面表现一般，有较大改进空间",
        2: f"在{dimension_name}方面表现良好，符合基本要求",
        3: f"在{dimension_name}方面表现优秀，达到高标准要求"
    }
    
    return {
        'score': base_score,
        'reason': reasons.get(base_score, f"{dimension_name}评分: {base_score}分")
    }

def generate_recommendations(scores, criteria_content):
    """基于评分结果生成改进建议"""
    recommendations = []
    
    # 找出得分较低的维度
    low_score_dimensions = [name for name, data in scores.items() if data['score'] <= 1]
    medium_score_dimensions = [name for name, data in scores.items() if data['score'] == 2]
    
    # 针对低分维度给出建议
    for dimension in low_score_dimensions:
        if '创意' in dimension:
            recommendations.append("建议增强创意表现，尝试更新颖的视觉元素或概念")
        elif '品牌' in dimension:
            recommendations.append("建议加强品牌元素的体现，确保与品牌调性一致")
        elif '技术' in dimension or '质量' in dimension:
            recommendations.append("建议提升制作质量，注意技术规范和细节处理")
        elif '受众' in dimension:
            recommendations.append("建议更精准地定位目标受众，优化内容匹配度")
        else:
            recommendations.append(f"建议重点改进{dimension}方面的表现")
    
    # 针对中等分维度给出建议
    for dimension in medium_score_dimensions:
        recommendations.append(f"在{dimension}方面可以进一步优化提升")
    
    # 如果没有具体建议，给出通用建议
    if not recommendations:
        recommendations = [
            "整体表现良好，可以考虑在细节方面进一步完善",
            "建议关注用户反馈，持续优化素材效果"
        ]
    
    return recommendations[:3]  # 最多返回3条建议

@app.route('/api/reset', methods=['POST'])
def reset_system():
    try:
        # 清空所有数据
        import shutil
        
        # 删除上传的文件
        for folder in ['uploads/criteria', 'uploads/materials']:
            if os.path.exists(folder):
                shutil.rmtree(folder)
                os.makedirs(folder, exist_ok=True)
        
        # 删除数据文件
        for folder in ['data/criteria', 'data/materials', 'data/analysis']:
            if os.path.exists(folder):
                shutil.rmtree(folder)
                os.makedirs(folder, exist_ok=True)
        
        return jsonify({
            'success': True,
            'message': '系统已重置'
        })
    
    except Exception as e:
        return jsonify({'error': f'重置失败: {str(e)}'}), 500

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/uploads/materials/<filename>')
def uploaded_material(filename):
    return send_from_directory('uploads/materials', filename)

@app.route('/uploads/criteria/<filename>')
def uploaded_criteria(filename):
    return send_from_directory('uploads/criteria', filename)

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': '文件太大，请选择小于100MB的文件'}), 413

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 广告素材评分系统")
    print("=" * 60)
    print("📊 系统功能:")
    print("  1. 上传衡量标准文档")
    print("  2. 上传广告素材")
    print("  3. 智能分析素材")
    print("  4. 查看评分结果")
    print("=" * 60)
    print("🌐 本地访问: http://localhost:8888")
    print("🌐 公网访问: http://0.0.0.0:8888")
    print("=" * 60)
    app.run(debug=False, host='0.0.0.0', port=8888)