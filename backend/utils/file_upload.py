"""
文件上传工具模块
处理图片上传、保存及路径管理，文件保存到D盘指定目录
"""
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from backend.config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS


def allowed_file(filename):
    """检查文件扩展名是否在允许列表中"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_file(file):
    """
    保存上传的文件到D盘指定目录
    :param file: FileStorage对象
    :return: 保存后的相对路径，失败返回None
    """
    if file and allowed_file(file.filename):
        # 使用日期分目录存储，避免单目录文件过多
        date_dir = datetime.now().strftime('%Y%m')
        save_dir = os.path.join(UPLOAD_FOLDER, date_dir)
        os.makedirs(save_dir, exist_ok=True)

        # 生成唯一文件名防止冲突
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(save_dir, filename)
        file.save(filepath)

        # 返回相对路径，供前端访问
        return f"/uploads/{date_dir}/{filename}"
    return None
