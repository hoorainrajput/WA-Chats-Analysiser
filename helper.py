from collections import Counter

from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
import emoji

extract = URLExtract()

# Stop-words to filter out common filler words from word analysis
STOP_WORDS = {
    "the", "a", "an", "is", "it", "in", "on", "at", "to", "for",
    "of", "and", "or", "but", "this", "that", "was", "are", "be",
    "with", "you", "i", "me", "my", "we", "he", "she", "they",
    "do", "did", "not", "no", "so", "up", "if", "ok", "okay",
    "ha", "lol", "yes", "yeah", "yep", "haha", "hi", "hey",
}


def _filter_user(df: pd.DataFrame, user: str) -> pd.DataFrame:
    """Return df filtered to a specific user (or unfiltered for 'Overall')."""
    if user != "Overall":
        return df[df["user"] == user].copy()
    return df.copy()


#  1. Top Statistics 
def fetch_stats(user: str, df: pd.DataFrame):
    """Return (num_messages, total_words, media_count, link_count)."""
    data = _filter_user(df, user)

    num_messages = len(data)

    words = []
    for msg in data["message"].dropna():
        if isinstance(msg, str):
            words.extend(msg.split())

    num_media = data[data["message"] == "<Media omitted>"].shape[0]

    links = []
    for msg in data["message"].dropna():
        if isinstance(msg, str):
            links.extend(list(extract.gen_urls(msg)))

    return num_messages, len(words), num_media, len(links)


#  2. Monthly Timeline 
# def monthly_timeline(user: str, df: pd.DataFrame) -> pd.DataFrame:
    data = _filter_user(df, user)
    timeline = (
        data.groupby(["year", "month_num", "month"])
        .size()
        .reset_index(name="message")
    )
    timeline["time"] = timeline["month"] + "-" + timeline["year"].astype(str)
    return timeline


#  3. Daily Timeline 
def daily_timeline(user: str, df: pd.DataFrame) -> pd.DataFrame:
    data = _filter_user(df, user)
    daily = data.groupby("only_date").size().reset_index(name="message")
    return daily

#  4. Week Activity Map 
def week_activity_map(user: str, df: pd.DataFrame) -> pd.Series:
    data = _filter_user(df, user)
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    counts = data["day_name"].value_counts()
    # Reindex to preserve weekday order where available
    return counts.reindex([d for d in day_order if d in counts.index])


#  5. Month Activity Map 
def month_activity_map(user: str, df: pd.DataFrame) -> pd.Series:
    data = _filter_user(df, user)
    month_order = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]
    counts = data["month"].value_counts()
    return counts.reindex([m for m in month_order if m in counts.index])


#  6. Activity Heatmap 
def activity_heatmap(user: str, df: pd.DataFrame) -> pd.DataFrame:
    data = _filter_user(df, user)

    data["period"] = data["hour"].apply(
        lambda h: (
            "Morning"   if 5  <= h < 12 else
            "Afternoon" if 12 <= h < 17 else
            "Evening"   if 17 <= h < 21 else
            "Night"
        )
    )

    heatmap = data.pivot_table(
        index="day_name",
        columns="period",
        values="message",
        aggfunc="count",
    ).fillna(0)

    days_order   = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    period_order = ["Morning", "Afternoon", "Evening", "Night"]

    heatmap = heatmap.reindex(
        index=[d for d in days_order if d in heatmap.index],
        columns=[p for p in period_order if p in heatmap.columns],
    )
    return heatmap
#  7. Most Busy Users ─
def most_busy_users(df: pd.DataFrame):
    """Return (top_counts Series, percent DataFrame)."""
    filtered = df[df["user"] != "group_notification"]
    x = filtered["user"].value_counts().head(10)

    counts = filtered["user"].value_counts().reset_index()
    counts.columns = ["Name", "Count"]
    counts["Percent (%)"] = (counts["Count"] / len(filtered) * 100).round(2)
    return x, counts[["Name", "Percent (%)"]]


# 8. Word Cloud 
def create_wordcloud(user: str, df: pd.DataFrame):
    data = _filter_user(df, user)
    temp = data[
        (data["user"] != "group_notification") &
        (data["message"] != "<Media omitted>")
    ]

    # Filter stop-words before generating cloud
    words = []
    for msg in temp["message"].dropna().astype(str):
        for w in msg.lower().split():
            if len(w) > 2 and w not in STOP_WORDS:
                words.append(w)

    text = " ".join(words) if words else "no words found"

    wc = WordCloud(
        width=800,
        height=400,
        min_font_size=10,
        background_color="white",
        colormap="viridis",
        max_words=150,
    )
    return wc.generate(text)


#  9. Most Common Words 
def most_common_words(user: str, df: pd.DataFrame) -> pd.DataFrame:
    data = _filter_user(df, user)
    temp = data[
        (data["user"] != "group_notification") &
        (data["message"] != "<Media omitted>")
    ]

    words = []
    for msg in temp["message"].dropna():
        for word in str(msg).lower().split():
            if len(word) > 2 and word not in STOP_WORDS:
                words.append(word)

    if not words:
        return pd.DataFrame(columns=[0, 1])

    return pd.DataFrame(Counter(words).most_common(20))


# 10. Emoji Analysis 
def emoji_helper(user: str, df: pd.DataFrame) -> pd.DataFrame:
    data = _filter_user(df, user)

    emojis = []
    for msg in data["message"].dropna():
        for char in str(msg):
            if char in emoji.EMOJI_DATA:
                emojis.append(char)

    if not emojis:
        return pd.DataFrame(columns=[0, 1])

    return pd.DataFrame(Counter(emojis).most_common(10))
