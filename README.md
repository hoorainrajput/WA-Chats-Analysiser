# 💬 WhatsApp Chat Analyzer

A Streamlit web app that turns any exported WhatsApp chat into rich, interactive visuals — timelines, heatmaps, word clouds, emoji stats, and more.

---

## ✨ Features

| Feature | What it shows |
|---|---|
| 📊 Top Statistics | Total messages, words, media, and links |
| 📅 Monthly Timeline | Message trend across months |
| 📆 Daily Timeline | Day-by-day activity over the full chat history |
| 🗺️ Activity Map | Most active day of week & month |
| 🔥 Weekly Heatmap | Activity by day × time-of-day (Morning / Afternoon / Evening / Night) |
| 👥 Most Busy Users | Top contributors (group chats only) |
| ☁️ Word Cloud | Most frequent words, stop-words filtered |
| 🔤 Common Words | Bar chart of top 20 words |
| 😂 Emoji Analysis | Top 10 emojis + pie chart |

All features work for **individual users** or the **entire group**.

---

## 🚀 Getting Started

### 1 · Prerequisites

- Python 3.9 or higher
- pip

### 2 · Install dependencies

```bash
pip install streamlit matplotlib seaborn wordcloud urlextract emoji pandas
```

### 3 · Run the app

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## 📤 How to Export a WhatsApp Chat

1. Open WhatsApp and go to the chat or group you want to analyze
2. Tap **⋮ (three dots) → More → Export Chat**
3. Select **Without Media**
4. Save the `.txt` file to your device
5. Upload it in the app's sidebar

> Works with both **Android** and **iOS** exports in 12-hr and 24-hr formats.

---

## 🗂️ Project Structure

```
whatsapp-chat-analyzer/
│
├── app.py               # Streamlit UI — all sections and charts
├── helper.py            # Analysis functions (stats, timelines, emoji, etc.)
├── my_preprocessor.py   # Parses raw .txt export into a clean DataFrame
└── README.md
```

### File responsibilities

**`my_preprocessor.py`**  
Reads the raw `.txt` file line by line, extracts timestamps and messages using a regex that handles 12-hr/24-hr and 2-/4-digit year formats, splits sender names from message text, and enriches the DataFrame with time columns (year, month, day_name, hour, etc.).

**`helper.py`**  
Pure analysis functions — no UI code. Each function accepts a `user` string and a DataFrame, filters to the selected user if needed, and returns the data needed for a specific chart or stat block.

**`app.py`**  
Streamlit front-end. Handles file upload, calls `preprocess()`, builds the sidebar, and renders all 9 analysis sections with charts.

---

## 🛠️ Improvements in this version

- **Stop-word filtering** — common filler words removed from Word Cloud and Common Words analysis
- **Ordered axes** — weekday and month bars follow natural calendar order
- **Highlighted max bar** — the busiest day/month stands out with a distinct color
- **Heatmap annotations** — actual message counts shown inside each cell
- **Better metric formatting** — large numbers shown with commas (e.g. 12,345)
- **Robust multi-line message handling** — continuation lines correctly appended
- **Cleaner code** — shared `_filter_user()` helper, type hints, consistent style

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Web UI framework |
| `pandas` | Data wrangling |
| `matplotlib` | Charts and plots |
| `seaborn` | Heatmap styling |
| `wordcloud` | Word cloud image |
| `urlextract` | Link detection |
| `emoji` | Emoji detection |

---

## 👩‍💻 Author

Built with Python & Streamlit.  
Feel free to fork, improve, and share! ⭐
