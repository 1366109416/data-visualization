
# 图片处理工具模块

import streamlit as st
import os
import base64
from PIL import Image
import io

def get_image_base64(image_path):
    """
    将图片转换为base64编码，用于在HTML中嵌入
    """
    try:
        if os.path.exists(image_path):
            with open(image_path, "rb") as img_file:
                return base64.b64encode(img_file.read()).decode()
    except Exception:
        pass
    return None

def display_logo_safe(logo_name, alt_text, width=100, use_container_width=False):
    """
    安全显示Logo图片，如果文件不存在则显示文本
    """
    # 可能的图片路径列表
    possible_paths = [
        f"assets/{logo_name}",
        f"../assets/{logo_name}",
        f"./assets/{logo_name}",
        logo_name
    ]
    
    image_found = False
    for path in possible_paths:
        try:
            if os.path.exists(path):
                if use_container_width:
                    st.image(path, use_container_width=True, caption=alt_text)
                else:
                    st.image(path, width=width, caption=alt_text)
                image_found = True
                break
        except Exception:
            continue
    
    if not image_found:
        # 显示替代文本
        st.markdown(f"<div style='text-align: center; border: 1px solid #ccc; padding: 10px; width: {width}px;'>{alt_text}</div>", 
                   unsafe_allow_html=True)

def create_assets_directory():
    """
    创建assets目录（如果不存在）
    """
    if not os.path.exists("assets"):
        os.makedirs("assets")
        st.info("已创建assets目录，请将WUT.png和efrei.png文件放入该目录")

def check_assets_exist():
    """
    检查必要的图片资源是否存在
    """
    required_files = ["assets/WUT.png", "assets/efrei.png"]
    missing_files = []
    
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    return missing_files