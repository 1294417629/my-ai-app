import streamlit as st
import requests
import base64

# 设置页面标题
st.set_page_config(page_title="AI 虚拟试衣间 (超长等待版)", layout="wide")

# --- 侧边栏设置 ---
with st.sidebar:
    st.header("⚙️ API 设置")
    # 帮你预填好了你刚才测试通过的地址
    base_url = st.text_input("Base URL", value="https://yinli.one/v1", help="必须以 /v1 结尾")
    api_key = st.text_input("API Key (密钥)", type="password")
    model_name = st.text_input("模型名称", value="gemini-3-pro-image-preview")

st.title("👗 AI 虚拟试衣间")
st.caption("⚠️ 注意：为了防止中断，超时时间已延长至 10 分钟。请耐心等待，不要刷新页面。")

col1, col2 = st.columns(2)
with col1:
    m_img = st.file_uploader("1. 上传模特图", type=['jpg', 'png', 'jpeg'], key="m")
    if m_img: st.image(m_img, width=250)
with col2:
    g_img = st.file_uploader("2. 上传服装图", type=['jpg', 'png', 'jpeg'], key="g")
    if g_img: st.image(g_img, width=250)

# 提示词可以修改
prompt_text = st.text_area("提示词 (Prompt)", value="Swap the clothes. The person in the first image should wear the garment from the second image. Keep the model's pose, face, and body shape 100% unchanged. Keep the garment texture and details 100% unchanged.", height=100)

if st.button("🚀 开始长时间生成", type="primary"):
    # 简单的非空检查
    if not base_url or not api_key or not m_img or not g_img:
        st.error("❌ 请检查：Key、URL 和两张图片是否都已准备好？")
    else:
        # 1. 自动处理 URL
        target_url = base_url.rstrip('/')
        if "chat/completions" not in target_url:
             target_url = f"{target_url}/chat/completions"
        
        # 2. 图片转 Base64
        b64_m = base64.b64encode(m_img.getvalue()).decode('utf-8')
        b64_g = base64.b64encode(g_img.getvalue()).decode('utf-8')

        # 3. 准备发送的数据
        payload = {
            "model": model_name,
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt_text},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_m}"}},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_g}"}}
                ]
            }],
            "max_tokens": 4096 
        }
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        try:
            # 显示加载动画
            with st.spinner("☕️ 正在让 AI 绘图，请喝杯水稍等 (最长等待 10 分钟)..."):
                
                # --- 🔥 关键修改：超时时间改为 600 秒 (10分钟) ---
                response = requests.post(target_url, headers=headers, json=payload, timeout=600)
                
            # 4. 处理结果
            if response.status_code == 200:
                res = response.json()
                try:
                    content = res['choices'][0]['message']['content']
                    st.success("✨ 终于生成成功了！")
                    st.write(content) # 图片通常包含在这里面
                    
                    # 以防万一，把原始数据折叠显示
                    with st.expander("查看原始 JSON 数据"):
                        st.json(res)
                except:
                    st.warning("服务器返回了 200 成功，但数据格式有点奇怪，无法自动提取图片：")
                    st.json(res)
            else:
                st.error(f"❌ 服务器报错，状态码: {response.status_code}")
                # 显示服务器返回的具体错误原因，方便排查
                st.text_area("错误详情:", value=response.text)

        except requests.exceptions.ReadTimeout:
            st.error("❌ 10 分钟了还没返回结果，看来服务器太卡了，请稍后再试。")
        except Exception as e:
            st.error(f"❌ 发生程序错误: {e}")