import streamlit as st
import pandas as pd
import os
import random

# =================页面配置=================
st.set_page_config(page_title="竞彩销售业务培训考试 (随机版)", layout="centered")

# =================数据加载函数 =================
@st.cache(allow_output_mutation=True)
def load_data():
    file_path = "竞彩销售.xlsx"
    
    if not os.path.exists(file_path):
        st.error(f"❌ 错误：找不到文件 '{file_path}'。\n请确保该文件与脚本在同一目录 (D:\\exam\\) 下。")
        return None
    
    try:
        df = pd.read_excel(file_path)
        df.columns = df.columns.str.strip()
        
        required_cols = ['题型', '题目', '答案']
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            st.error(f"❌ Excel 表格缺少必要列：{missing}")
            return None
        
        df['题型'] = df['题型'].astype(str).str.strip()
        df['答案'] = df['答案'].astype(str).str.strip().str.upper()
        
        if '分值' in df.columns:
            df['分值'] = pd.to_numeric(df['分值'], errors='coerce').fillna(0)
        else:
            df['分值'] = 1 
            
        if '答案解析' not in df.columns:
            df['答案解析'] = "暂无解析"
        else:
            df['答案解析'] = df['答案解析'].fillna("暂无解析")
            
        return df
        
    except Exception as e:
        st.error(f"❌ 读取 Excel 失败：{str(e)}")
        return None

# =================初始化会话状态=================
if 'quiz_started' not in st.session_state:
    st.session_state.quiz_started = False
if 'current_step' not in st.session_state:
    st.session_state.current_step = 0  # 当前是第几步（对应随机列表的索引）
if 'score' not in st.session_state:
    st.session_state.score = 0
if 'history' not in st.session_state:
    st.session_state.history = []
if 'last_submitted' not in st.session_state:
    st.session_state.last_submitted = False
if 'shuffled_indices' not in st.session_state:
    st.session_state.shuffled_indices = [] # 存储随机后的题目索引顺序

# =================侧边栏=================
with st.sidebar:
    st.header("📊 考试控制台")
    
    df = load_data()
    
    if df is None:
        st.stop() 
        
    total_questions = len(df)
    st.success(f"✅ 成功加载 {total_questions} 道题 (随机模式)")
    
    if st.session_state.quiz_started:
        # 计算当前进度
        current_q_num = st.session_state.current_step + 1
        st.write(f"📍 进度：{current_q_num} / {total_questions}")
        st.write(f"🏆 得分：{st.session_state.score}")
        
        st.write("---")
        st.subheader("📝 答题记录")
        if len(st.session_state.history) > 0:
            for i, h in enumerate(st.session_state.history):
                status_icon = "✅" if h['is_correct'] else "❌"
                # 显示原题号（可选）和题型
                st.caption(f"{i+1}. {status_icon} {h['type']} (+{h['points']}分)")
        else:
            st.caption("暂未答题")
            
        if st.button("🔄 重新开始考试 (重新随机)"):
            st.session_state.quiz_started = False
            st.session_state.current_step = 0
            st.session_state.score = 0
            st.session_state.history = []
            st.session_state.last_submitted = False
            st.session_state.shuffled_indices = [] # 清空随机顺序
            st.experimental_rerun()
    else:
        st.info("👈 点击下方按钮开始考试\n(题目顺序将随机打乱)")
        if st.button("🚀 开始考试"):
            st.session_state.quiz_started = True
            st.session_state.current_step = 0
            st.session_state.score = 0
            st.session_state.history = []
            st.session_state.last_submitted = False
            # 【核心逻辑】生成随机索引列表 [2, 0, 5, 1, ...]
            st.session_state.shuffled_indices = list(range(total_questions))
            random.shuffle(st.session_state.shuffled_indices)
            st.experimental_rerun()

# =================主界面逻辑=================
if not st.session_state.quiz_started:
    st.title("🎯 竞彩销售业务培训考试系统")
    st.markdown("""
    ### 欢迎参加本次考核
    
    **考试说明：**
    - 🎲 **题目顺序已随机打乱**，每次重新开始考试顺序都会不同。
    - 包含 **单选题**、**多选题**、**判断题**。
    - 提交后立即显示结果与解析。
    
    > ⚠️ 请确保 `竞彩销售.xlsx` 文件已放置在 `D:\\exam\\` 目录下。
    """)
    st.warning("请在左侧侧边栏点击【开始考试】按钮进入答题界面。")

else:
    # 检查是否已完成所有题目
    if st.session_state.current_step >= len(df):
        st.title("🎉 考试结束！")
        st.metric("最终得分", f"{st.session_state.score} 分")
        
        st.subheader("📋 详细答卷回顾")
        for i, h in enumerate(st.session_state.history):
            with st.expander(f"第 {i+1} 题：{h['question'][:50]}... ({'✅ 正确' if h['is_correct'] else '❌ 错误'})"):
                st.write(f"**题型**：{h['type']}")
                st.write(f"**您的答案**：{h['user_ans']}")
                st.write(f"**正确答案**：{h['correct_ans']}")
                st.write(f"**得分**：{h['points']}")
                st.info(f"**解析**：{h['analysis']}")
        
        if st.button("🔄 再考一次 (新顺序)"):
            st.session_state.quiz_started = False
            st.session_state.current_step = 0
            st.session_state.score = 0
            st.session_state.history = []
            st.session_state.last_submitted = False
            st.session_state.shuffled_indices = []
            st.experimental_rerun()
            
    else:
        # 【核心逻辑】通过随机索引列表获取当前题目
        real_index = st.session_state.shuffled_indices[st.session_state.current_step]
        current_q = df.iloc[real_index]
        
        q_type = current_q['题型']
        question_text = current_q['题目']
        correct_ans_raw = current_q['答案']
        analysis_text = current_q['答案解析']
        points = int(current_q['分值'])
        
        st.title(f"第 {st.session_state.current_step + 1} 题")
        st.markdown(f"### {question_text}")
        st.caption(f"📌 题型：{q_type}  |  💰 分值：{points}")
        
        options_map = {}
        available_options = []
        
        for letter in ['A','B','C','D','E','F','G','H','I']:
            col_name = f'选项{letter}'
            if col_name in df.columns:
                val = current_q[col_name]
                if pd.notna(val) and str(val).strip() != '':
                    clean_val = str(val).strip()
                    options_map[clean_val] = letter
                    available_options.append(clean_val)
        
        if not available_options:
            st.error("⚠️ 该题目在 Excel 中未找到有效选项。")
            if st.button("跳过此题"):
                st.session_state.current_step += 1
                st.session_state.last_submitted = False
                st.experimental_rerun()
            st.stop()

        user_input = None
        
        # 适配旧版 Streamlit (无 index=None, 无 key)
        if '单选' in q_type:
            user_input = st.radio("请选择一个正确答案：", available_options)
            
        elif '多选' in q_type:
            user_input = st.multiselect("请选择所有正确答案（可多选）：", available_options)
            
        elif '判断' in q_type:
            if len(available_options) >= 2:
                judge_opts = available_options[:2]
            else:
                judge_opts = ["对", "错"]
            user_input = st.radio("请判断正误：", judge_opts)
            
        else:
            user_input = st.radio("请选择：", available_options)

        can_submit = not st.session_state.last_submitted
        
        if can_submit:
            if st.button("✅ 提交答案"):
                if isinstance(user_input, list) and len(user_input) == 0:
                    st.error("⚠️ 多选题请至少选择一个答案！")
                else:
                    if isinstance(user_input, list):
                        valid_selection = True
                        selected_letters = []
                        for text in user_input:
                            if text in options_map:
                                selected_letters.append(options_map[text])
                            else:
                                valid_selection = False
                        if not valid_selection:
                            st.error("系统内部错误：选项映射失败。")
                            st.stop()
                        selected_letters.sort()
                        user_ans_str = "".join(selected_letters)
                    else:
                        if user_input in options_map:
                            user_ans_str = options_map[user_input]
                        else:
                            st.error("系统内部错误：选项映射失败。")
                            st.stop()
                    
                    clean_correct = "".join(sorted(correct_ans_raw.replace(',', '').replace(' ', '').upper()))
                    
                    is_correct = (user_ans_str == clean_correct)
                    earned_points = points if is_correct else 0
                    
                    if is_correct:
                        st.success(f"🎉 回答正确！ (+{earned_points}分)")
                    else:
                        st.error(f"❌ 回答错误。正确答案是：**{clean_correct}**")
                    
                    st.info(f"📖 **解析**：{analysis_text}")
                    
                    st.session_state.score += earned_points
                    st.session_state.history.append({
                        "index": real_index, # 记录原始索引
                        "question": question_text,
                        "type": q_type,
                        "user_ans": user_ans_str,
                        "correct_ans": clean_correct,
                        "is_correct": is_correct,
                        "points": earned_points,
                        "analysis": analysis_text
                    })
                    
                    st.session_state.last_submitted = True
                    st.session_state.current_step += 1
                    st.experimental_rerun()
        else:
            st.info("答案已提交，请点击下方按钮继续。")
            
        if st.session_state.last_submitted:
             if st.button("➡️ 继续下一题"):
                 st.session_state.last_submitted = False
                 st.experimental_rerun()
  