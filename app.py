import streamlit as st
import re
from confluence import get_all_pages, get_pages_by_ancestor, get_page_full, update_page_metadata
from tree import build_page_tree, build_tree_for_select, build_id_map

st.set_page_config(page_title="批量改名工具", layout="wide")
st.title("📝 Confluence 批量改名 (末尾括号修正版)")

if 'tree_data' not in st.session_state:
    st.session_state.tree_data, st.session_state.id_map = [], {}

with st.sidebar:
    st.header("1. 认证")
    u_mail = st.text_input("Email")
    u_token = st.text_input("API Token", type="password")
    st.header("2. 范围")
    s_key = st.text_input("空间 Key")
    a_id = st.text_input("父页面 ID (可选)")
    st.header("3. 正则配置")
    # 使用增强版正则：支持中英文括号，支持末尾空格
    pattern = st.text_input("Regex", value=r"[（(]2[）)]\s*$")
    replacement = st.text_input("替换为", value=".")

if st.button("加载页面树"):
    try:
        pages = get_pages_by_ancestor(s_key, a_id, u_mail, u_token) if a_id else get_all_pages(s_key, u_mail, u_token)
        roots = build_page_tree(pages)
        st.session_state.tree_data = [build_tree_for_select(r) for r in roots]
        st.session_state.id_map = build_id_map(roots)
        st.success("页面结构加载成功！")
    except Exception as e:
        st.error(f"加载失败: {e}")

if st.session_state.tree_data:
    from streamlit_tree_select import tree_select
    st.divider()
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("勾选要修改的页面")
        selected = tree_select(st.session_state.tree_data, no_cascade=True, check_model="all")
        checked_ids = selected.get("checked", [])
        st.write(f"已选中 {len(checked_ids)} 个节点")

    with col2:
        st.subheader("执行与状态")
        if checked_ids and st.button("🚀 开始批量执行修改", type="primary"):
            with st.status("正在处理...") as s:
                for pid in checked_ids:
                    # 1. 获取最新数据
                    data = get_page_full(pid, u_mail, u_token)
                    old_title = data['title']
                    
                    # 2. 正则尝试替换
                    new_title = re.sub(pattern, replacement, old_title)
                    
                    # 调试：检查是否匹配
                    if new_title == old_title:
                        st.write(f"🟡 未匹配: `{old_title}` (检查正则或全半角)")
                    else:
                        try:
                            update_page_metadata(pid, new_title, data['body']['storage']['value'], u_mail, u_token)
                            st.write(f"✅ 修改成功: `{old_title}` ➔ `{new_title}`")
                        except Exception as e:
                            st.error(f"❌ 修改失败 `{old_title}`: {e}")
                s.update(label="任务处理结束", state="complete")