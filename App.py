import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
import my_preprocessor
import helper

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
    <style>
        .block-container { padding-top: 1.5rem; }
        .stMetric label { font-size: 0.85rem; color: #666; }
        .stMetric .metric-container { background: #f8f9fa; border-radius: 8px; padding: 0.5rem; }
    </style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("💬 WhatsApp Chat Analyzer")
st.sidebar.caption("Analyze your exported WhatsApp chats with ease.")

uploaded_file = st.sidebar.file_uploader("📂 Upload chat file (.txt)", type=["txt"])

# ── Landing screen ────────────────────────────────────────────────────────────
if uploaded_file is None:
    st.title("💬 WhatsApp Chat Analyzer")
    st.markdown("### Welcome! Get deep insights from any WhatsApp conversation.")

    col1, col2, col3 = st.columns(3)
    col1.info("📊 Message & word stats")
    col2.info("🗓️ Activity timelines")
    col3.info("😂 Emoji & word clouds")

    with st.expander("📤 How to export your WhatsApp chat", expanded=True):
        st.markdown("""
        1. Open any WhatsApp chat or group
        2. Tap **⋮ → More → Export Chat**
        3. Choose **Without Media**
        4. Save the `.txt` file and upload it here
        """)
    st.stop()

# ── Read & parse file ─────────────────────────────────────────────────────────
try:
    data = uploaded_file.getvalue().decode("utf-8-sig", errors="ignore")
except Exception as e:
    st.error(f"❌ Could not read file: {e}")
    st.stop()

try:
    df = my_preprocessor.preprocess(data)
except ValueError as e:
    st.error(f"❌ {e}")
    st.stop()
except Exception as e:
    st.error(f"❌ Unexpected error while parsing: {e}")
    st.stop()

if df is None or df.empty:
    st.error("❌ File appears empty or in an unsupported format.")
    st.stop()

if "user" not in df.columns:
    st.error("❌ Could not find user data. Is this a valid WhatsApp export?")
    st.stop()

# ── User selector ─────────────────────────────────────────────────────────────
user_list = df["user"].unique().tolist()
user_list = [u for u in user_list if u and u != "group_notification" and str(u).strip()]
user_list.sort()
user_list.insert(0, "Overall")

selected_user = st.sidebar.selectbox("👤 Analyze for", user_list)
st.sidebar.caption("Choose 'Overall' to see full group stats.")

if not st.sidebar.button("🔍 Show Analysis", use_container_width=True):
    st.info("👈 Select a user and click **Show Analysis** to begin.")
    st.stop()

# ═══════════════════════════════════════════════════════════════════════════════
# ANALYSIS SECTIONS
# ═══════════════════════════════════════════════════════════════════════════════

# ── 1. Top Statistics ─────────────────────────────────────────────────────────
try:
    num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)

    st.title("📊 Top Statistics")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💬 Total Messages", f"{num_messages:,}")
    c2.metric("📝 Total Words", f"{words:,}")
    c3.metric("🖼️ Media Shared", f"{num_media_messages:,}")
    c4.metric("🔗 Links Shared", f"{num_links:,}")
except Exception as e:
    st.warning(f"⚠️ Stats error: {e}")

st.divider()

# ── 2. Monthly Timeline ───────────────────────────────────────────────────────
try:
    st.title("📅 Monthly Timeline")
    timeline = helper.monthly_timeline(selected_user, df)

    fig, ax = plt.subplots(figsize=(13, 4))
    ax.plot(timeline["time"], timeline["message"], color="#25D366", marker="o",
            linewidth=2.5, markersize=5)
    ax.fill_between(timeline["time"], timeline["message"], alpha=0.12, color="#25D366")
    ax.set_ylabel("Messages")
    ax.yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    plt.xticks(rotation=65, ha="right", fontsize=9)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
except Exception as e:
    st.warning(f"⚠️ Monthly timeline error: {e}")

# ── 3. Daily Timeline ─────────────────────────────────────────────────────────
try:
    st.title("📆 Daily Timeline")
    daily_timeline = helper.daily_timeline(selected_user, df)

    fig, ax = plt.subplots(figsize=(13, 4))
    ax.plot(daily_timeline["only_date"], daily_timeline["message"],
            color="#128C7E", linewidth=1.2)
    ax.set_ylabel("Messages")
    ax.yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    plt.xticks(rotation=65, ha="right", fontsize=8)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
except Exception as e:
    st.warning(f"⚠️ Daily timeline error: {e}")

st.divider()

# ── 4. Activity Map ───────────────────────────────────────────────────────────
try:
    st.title("🗺️ Activity Map")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📅 Most Active Day")
        busy_day = helper.week_activity_map(selected_user, df)
        fig, ax = plt.subplots()
        bars = ax.bar(busy_day.index, busy_day.values,
                      color=["#8338EC" if v == busy_day.max() else "#c9b8f5" for v in busy_day.values])
        ax.set_ylabel("Messages")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("📆 Most Active Month")
        busy_month = helper.month_activity_map(selected_user, df)
        fig, ax = plt.subplots()
        bars = ax.bar(busy_month.index, busy_month.values,
                      color=["#FB5607" if v == busy_month.max() else "#fdc4a3" for v in busy_month.values])
        ax.set_ylabel("Messages")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
except Exception as e:
    st.warning(f"⚠️ Activity map error: {e}")

# ── 5. Weekly Heatmap ─────────────────────────────────────────────────────────
try:
    st.title("🔥 Weekly Activity Heatmap")
    user_heatmap = helper.activity_heatmap(selected_user, df)

    fig, ax = plt.subplots(figsize=(10, 4))
    sns.heatmap(user_heatmap, ax=ax, cmap="YlOrRd", linewidths=0.5,
                annot=True, fmt=".0f", annot_kws={"size": 9})
    ax.set_xlabel("")
    ax.set_ylabel("")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
except Exception as e:
    st.warning(f"⚠️ Heatmap error: {e}")

st.divider()

# ── 6. Most Busy Users (group only) ──────────────────────────────────────────
if selected_user == "Overall":
    try:
        st.title("👥 Most Busy Users")
        x, new_df = helper.most_busy_users(df)

        col1, col2 = st.columns(2)
        with col1:
            fig, ax = plt.subplots()
            ax.bar(x.index, x.values,
                   color=["#EF233C" if i == 0 else "#f4939d" for i in range(len(x))])
            ax.set_ylabel("Messages")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
        with col2:
            st.dataframe(new_df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.warning(f"⚠️ Busy users error: {e}")

    st.divider()

# ── 7. Word Cloud ─────────────────────────────────────────────────────────────
try:
    st.title("☁️ Word Cloud")
    df_wc = helper.create_wordcloud(selected_user, df)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(df_wc, interpolation="bilinear")
    ax.axis("off")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
except Exception as e:
    st.warning(f"⚠️ WordCloud error: {e}")

# ── 8. Most Common Words ──────────────────────────────────────────────────────
try:
    st.title("🔤 Most Common Words")
    most_common_df = helper.most_common_words(selected_user, df)

    if most_common_df.empty:
        st.info("No common words found.")
    else:
        fig, ax = plt.subplots(figsize=(10, 6))
        colors = plt.cm.Blues_r(
            [i / len(most_common_df) for i in range(len(most_common_df))]
        )
        ax.barh(most_common_df[0], most_common_df[1], color=colors)
        ax.invert_yaxis()
        ax.set_xlabel("Frequency")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
except Exception as e:
    st.warning(f"⚠️ Common words error: {e}")

st.divider()

# ── 9. Emoji Analysis ─────────────────────────────────────────────────────────
try:
    st.title("😂 Emoji Analysis")
    emoji_df = helper.emoji_helper(selected_user, df)

    if emoji_df.empty:
        st.info("No emojis found in this chat.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(
                emoji_df.rename(columns={0: "Emoji", 1: "Count"}),
                use_container_width=True,
                hide_index=True,
            )
        with col2:
            fig, ax = plt.subplots()
            wedges, texts, autotexts = ax.pie(
                emoji_df[1].head(8),
                labels=emoji_df[0].head(8),
                autopct="%0.1f%%",
                startangle=140,
                pctdistance=0.8,
            )
            for t in autotexts:
                t.set_fontsize(9)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
except Exception as e:
    st.warning(f"⚠️ Emoji analysis error: {e}")

st.caption("Built with using Streamlit · WhatsApp Chat Analyzer")
