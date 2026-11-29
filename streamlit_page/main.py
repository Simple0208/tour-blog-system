import streamlit as st
import requests

# -------------------------- 基础配置 --------------------------
st.set_page_config(page_title="文旅旅游攻略博客", layout="wide", initial_sidebar_state="expanded")
BACKEND_URL = "http://localhost:8000/api"

# -------------------------- 全局状态 --------------------------
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None

# 读取URL参数缓存登录信息
query_params = st.query_params
if st.session_state.user_id is None and "user_id" in query_params:
    try:
        st.session_state.user_id = int(query_params["user_id"])
        st.session_state.username = query_params["username"]
    except:
        pass

# AI面板状态
if "show_ai_panel" not in st.session_state:
    st.session_state.show_ai_panel = False
if "ai_input" not in st.session_state:
    st.session_state.ai_input = ""
if "ai_result" not in st.session_state:
    st.session_state.ai_result = ""

# 天气结果状态
if "weather_info" not in st.session_state:
    st.session_state.weather_info = ""

# -------------------------- 全局美化CSS --------------------------
custom_css = """
<style>
* {
    font-family: "Microsoft YaHei", sans-serif;
}
.logo-text {
    font-size: 22px;
    font-weight: bold;
    color: #227722;
}
.travel-card {
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    padding: 12px;
    margin-bottom: 16px;
    background: white;
}
.card-img {
    width: 100%;
    height: 200px;
    object-fit: cover;
    border-radius: 8px;
}
.category-box {
    background: #f6fbf6;
    padding: 15px;
    border-radius: 10px;
    margin-bottom: 20px;
    text-align: center;
}
.category-item {
    display: inline-block;
    padding: 8px 16px;
    margin: 6px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
.weather-card {
    background-color: #e6f0ff;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    color: #224499;
    white-space: pre-wrap;
    width: 100%;
    box-sizing: border-box;
}
.ai-panel-box {
    background-color: #f8f9fa;
    border-radius: 16px;
    padding: 24px;
    margin-top: 30px;
}
body {
    background-color: #fffaf5;
}
.login-container {
    max-width: 450px;
    margin: 80px auto;
    padding: 40px 32px;
    border-radius: 20px;
    box-shadow: 0 6px 24px rgba(240, 200, 170, 0.25);
    background: #ffffff;
}
.login-header {
    text-align: center;
    margin-bottom: 35px;
}
.login-icon {
    font-size: 40px;
    margin-bottom: 12px;
}
.login-title {
    font-size: 28px;
    font-weight: bold;
    color: #c97849;
    margin: 0;
}
.login-subtitle {
    font-size: 14px;
    color: #b89276;
    margin-top: 8px;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    background-color: #fff3ec;
    color: #c97849;
}
.stTabs [aria-selected="true"] {
    background-color: #f8c8b0 !important;
    color: #a05c33 !important;
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)


# -------------------------- 攻略详情弹窗 --------------------------
@st.dialog("攻略详情", width="large")
def show_post_detail(post_id):
    comment_key = f"new_comment_{post_id}"
    # 用独立临时变量，不直接绑定 text_input value
    if comment_key not in st.session_state:
        st.session_state[comment_key] = ""

    try:
        # 加载攻略详情
        post_response = requests.get(f"{BACKEND_URL}/posts/{post_id}")
        post_response.raise_for_status()
        post_data = post_response.json()
        st.subheader(post_data["title"])

        cover_img_url = post_data.get("cover_img", "")
        if cover_img_url and cover_img_url.startswith(("http://", "https://")):
            st.image(cover_img_url)

        st.markdown(post_data["content"])
        st.divider()
        st.markdown("### 全部评论")

        # 获取最新评论列表
        def load_comments():
            comment_response = requests.get(f"{BACKEND_URL}/posts/{post_id}/comments")
            comment_response.raise_for_status()
            return comment_response.json()

        comment_list = load_comments()
        if comment_list:
            for c in comment_list:
                st.markdown(f"- **用户ID:{c['user_id']}**: {c['content']}")
        else:
            st.info("暂无评论")

        st.divider()

        # ✅ 正确写法：纯key，不指定value参数
        new_comment = st.text_input("添加新评论", key=comment_key)

        if st.button("提交评论", key=f"submit_comment_{post_id}"):
            if new_comment.strip():
                requests.post(
                    f"{BACKEND_URL}/posts/comment",
                    json={"post_id": post_id, "content": new_comment},
                    params={"user_id": st.session_state.user_id}
                )
                # ✅ 清空session_state，然后刷新弹窗
                del st.session_state[comment_key]
                st.success("评论发布成功！")
                st.rerun()
    except Exception as e:
        st.error(f"加载攻略信息失败: {e}")


# -------------------------- 删除确认弹窗 --------------------------
@st.dialog("确认删除", width="small")
def confirm_delete_dialog(post_id):
    st.warning("确定要永久删除本条攻略吗？删除后数据无法恢复！")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("取消", use_container_width=True):
            st.rerun()
    with col2:
        if st.button("确认删除", type="primary", use_container_width=True):
            try:
                res = requests.delete(f"{BACKEND_URL}/posts/{post_id}", params={"user_id": st.session_state.user_id})
                res.raise_for_status()
                st.success("删除成功！")
                st.rerun()
            except Exception as e:
                st.error(f"删除失败: {e}")


# -------------------------- 独立登录页面 --------------------------
def show_login_page():
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    st.markdown("""
    <div class="login-header">
        <div class="login-icon">🌿</div>
        <div class="login-title">文旅旅游攻略</div>
        <div class="login-subtitle">登录进入文旅智能旅游平台</div>
    </div>
    """, unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["登录", "注册"])
    with tab1:
        login_user = st.text_input("👤 用户名", key="login_user")
        login_pwd = st.text_input("🔒 密码", type="password", key="login_pwd")
        if st.button("登录", type="primary", use_container_width=True):
            try:
                res = requests.post(f"{BACKEND_URL}/users/login",
                                    params={"username": login_user, "password": login_pwd})
                if res.status_code == 200:
                    data = res.json()
                    st.session_state.user_id = int(data["user_id"])
                    st.session_state.username = data["username"]
                    st.query_params["user_id"] = str(data["user_id"])
                    st.query_params["username"] = data["username"]
                    st.success("登录成功！正在跳转...")
                    st.rerun()
                else:
                    st.error("账号密码错误，请重试")
            except Exception as e:
                st.error(f"后端接口异常：{e}")
    with tab2:
        reg_user = st.text_input("👤 注册用户名", key="reg_user")
        reg_pwd = st.text_input("🔒 注册密码", type="password", key="reg_pwd")
        if st.button("注册", type="secondary", use_container_width=True):
            try:
                res = requests.post(f"{BACKEND_URL}/users/register", json={"username": reg_user, "password": reg_pwd})
                if res.status_code == 200:
                    st.success("注册成功，请前往登录！")
                else:
                    st.error("用户名已存在")
            except Exception as e:
                st.error(f"后端接口异常：{e}")
    st.markdown('</div>', unsafe_allow_html=True)


# -------------------------- 主页面 --------------------------
def show_main_page():
    # 顶部导航
    cols = st.columns([2, 6, 1.5, 1.5, 1.2])
    with cols[0]:
        st.markdown('<div class="logo-text">🌿 文旅旅游攻略</div>', unsafe_allow_html=True)
    with cols[1]:
        city_input = st.text_input("📍 查询城市天气 / 搜索旅游攻略", value="", placeholder="输入城市或攻略关键词")
    with cols[2]:
        st.write(f"欢迎 {st.session_state.username}")
    with cols[3]:
        if st.button("🤖 文旅AI助手", type="primary", use_container_width=True):
            st.session_state.show_ai_panel = not st.session_state.show_ai_panel
            st.rerun()
    with cols[4]:
        if st.button("退出登录", type="secondary", use_container_width=True):
            st.session_state.user_id = None
            st.session_state.username = None
            st.query_params.clear()
            st.rerun()

    # 左侧侧边栏
    with st.sidebar:
        st.header("📌 旅游分类")
        category_list = [
            "全部攻略", "周边短途游", "美食探店", "酒店民宿",
            "景点打卡", "自驾路线", "亲子旅行", "小众秘境"
        ]
        selected_category = st.radio("攻略分类", category_list)
        st.divider()
        st.header("📊 排序方式")
        sort_map = {"最新发布": "newest", "热度优先": "hot", "最多点赞": "comment"}
        sort_label = st.radio("排序", ["最新发布", "热度优先", "最多点赞"])
        sort_type = sort_map[sort_label]
        st.divider()
        st.header("👤 个人中心")
        if st.button("我的发布"):
            res = requests.get(f"{BACKEND_URL}/posts/my/posts", params={"user_id": st.session_state.user_id})
            st.json(res.json())
        if st.button("我的收藏"):
            res = requests.get(f"{BACKEND_URL}/posts/my/collects", params={"user_id": st.session_state.user_id})
            st.json(res.json())
        with st.expander("发布新攻略"):
            post_title = st.text_input("标题")
            post_content = st.text_area("攻略正文")
            post_category = st.selectbox("分类", category_list[1:])
            cover_url = st.text_input("封面图片链接（填写有效网址，留空则不显示图片）")
            if st.button("提交攻略"):
                payload = {
                    "title": post_title,
                    "content": post_content,
                    "category": post_category,
                    "cover_img": cover_url
                }
                requests.post(f"{BACKEND_URL}/posts/", json=payload, params={"user_id": st.session_state.user_id})
                st.success("攻略发布成功！")
                st.rerun()

    # 主内容 + 右侧天气
    main_col, right_col = st.columns([8, 1.2], gap="medium")
    with main_col:
        st.markdown("""
        <div class="category-box">
            <span class="category-item">🏞️ 景点周边游</span>
            <span class="category-item">🏨 酒店民宿</span>
            <span class="category-item">🍜 美食探店</span>
            <span class="category-item">🚗 自驾攻略</span>
            <span class="category-item">👨‍👩‍👧 亲子旅行</span>
            <span class="category-item">📷 拍照打卡</span>
        </div>
        """, unsafe_allow_html=True)
        posts = []
        try:
            res = requests.get(f"{BACKEND_URL}/posts/list",
                               params={"category": selected_category, "sort": sort_type, "keyword": city_input})
            posts = res.json()
        except Exception as e:
            st.warning(f"后端接口异常：{e}")
        if posts:
            card_cols = st.columns(3, gap="large")
            for idx, post in enumerate(posts):
                with card_cols[idx % 3]:
                    cover = post["cover_img"] if (post.get("cover_img") and post["cover_img"].startswith(
                        ("http://", "https://"))) else "https://picsum.photos/id/1036/400/250"
                    st.markdown(f"""
                    <div class="travel-card">
                        <img class="card-img" src="{cover}">
                        <h4>{post['title']}</h4>
                        <p style="font-size:13px;color:#666;">{post['content'][:80]}...</p>
                        <div style="font-size:12px;margin-top:8px;">
                            ❤️ {post['likes_count']} &nbsp;&nbsp; 💬 {post['comment_count']} &nbsp;&nbsp; ⭐ {post['collect_count']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    c1, c2, c3, c4 = st.columns(4)
                    with c1:
                        if st.button("点赞", key=f"like_{post['id']}"):
                            requests.post(f"{BACKEND_URL}/posts/{post['id']}/like",
                                          params={"user_id": st.session_state.user_id})
                            st.rerun()
                    with c2:
                        if st.button("收藏", key=f"collect_{post['id']}"):
                            requests.post(f"{BACKEND_URL}/posts/{post['id']}/collect",
                                          params={"user_id": st.session_state.user_id})
                            st.rerun()
                    with c3:
                        if st.button("查看详情", key=f"view_{post['id']}"):
                            show_post_detail(post["id"])
                    with c4:
                        if post.get("user_id") == st.session_state.user_id:
                            if st.button("删除", key=f"delete_btn_{post['id']}", type="secondary"):
                                confirm_delete_dialog(post["id"])

    # 右侧天气
    with right_col:
        w_top_cols = st.columns([1, 2])
        with w_top_cols[0]:
            st.markdown("🌤️", unsafe_allow_html=True)
        with w_top_cols[1]:
            if st.button("查询天气", key="weather_btn", use_container_width=True):
                try:
                    data = requests.get(f"{BACKEND_URL}/weather/city", params={"city": city_input}).json()
                    st.session_state.weather_info = f"{data['city']}\n{data['temp']}℃\n{data['weather']}"
                except Exception as e:
                    st.session_state.weather_info = f"天气接口异常: {str(e)}"
        if st.session_state.weather_info:
            st.markdown(
                f"""
                <div class="weather-card">
{st.session_state.weather_info}
                </div>
                """,
                unsafe_allow_html=True
            )
        st.divider()

    # AI面板
    if st.session_state.show_ai_panel:
        st.markdown('<div class="ai-panel-box">', unsafe_allow_html=True)
        st.subheader("🤖 文旅AI智能助手")
        st.session_state.ai_input = st.text_area(
            "请输入旅游问题",
            value=st.session_state.ai_input,
            placeholder="例如：杭州三天两夜怎么玩？推荐美食、景点、路线？",
            height=250
        )
        if st.button("✨ 立即提问", type="primary", use_container_width=True):
            if st.session_state.ai_input.strip():
                with st.spinner("AI正在思考..."):
                    try:
                        res = requests.post(f"{BACKEND_URL}/ai/chat", json={"query": st.session_state.ai_input})
                        st.session_state.ai_result = res.json()["answer"]
                    except Exception as e:
                        st.session_state.ai_result = f"请求异常：{str(e)}"
        if st.session_state.ai_result:
            st.markdown("### 📝 AI回答结果")
            st.markdown(st.session_state.ai_result)
        if st.button("关闭AI面板"):
            st.session_state.show_ai_panel = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # 页脚
    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:#777'>文旅旅游攻略博客 © 2026｜AI智能问答系统</div>",
        unsafe_allow_html=True
    )


# -------------------------- 路由判断 --------------------------
if st.session_state.user_id is None:
    show_login_page()
else:
    show_main_page()
