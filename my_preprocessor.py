import re
import pandas as pd


# Supports both 12-hr (am/pm) and 24-hr formats, 2 or 4 digit years
# Examples matched:
#   "1/14/23, 9:04 AM - "
#   "14/01/2023, 09:04 - "
_DATE_PATTERN = re.compile(
    r"^(\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}(?:\s?[AaPp][Mm])?)\s-\s"
)


def preprocess(data: str) -> pd.DataFrame:
    """
    Parse raw WhatsApp .txt export and return a structured DataFrame.

    Columns returned
    ----------------
    date, user, message, only_date, year, month_num, month,
    day, day_name, hour, minute
    """
    if not isinstance(data, str) or not data.strip():
        raise ValueError("Input data is empty or not a string.")

    messages: list[str] = []
    dates: list[str] = []

    for line in data.splitlines():
        line = line.strip()          # strip \r on Windows exports
        if not line:
            continue

        match = _DATE_PATTERN.match(line)
        if match:
            dates.append(match.group(1))
            messages.append(line[len(match.group(0)):])
        else:
            # Continuation of a multi-line message
            if messages:
                messages[-1] += " " + line

    if not messages:
        raise ValueError(
            "No messages found — make sure this is a valid WhatsApp .txt export."
        )

    df = pd.DataFrame({"message_date": dates, "user_message": messages})

    # ── Parse dates ───────────────────────────────────────────────────────────
    df["date"] = pd.to_datetime(
        df["message_date"], format="mixed", dayfirst=True, errors="coerce"
    )
    df = df[df["date"].notna()].reset_index(drop=True)

    if df.empty:
        raise ValueError(
            "Could not parse any valid timestamps. "
            "Please check the chat format (DD/MM/YY or MM/DD/YY)."
        )

    # ── Split sender from message ─────────────────────────────────────────────
    users: list[str] = []
    msgs: list[str] = []

    for entry in df["user_message"]:
        if isinstance(entry, str) and ": " in entry:
            parts = entry.split(": ", 1)
            users.append(parts[0].strip())
            msgs.append(parts[1])
        else:
            users.append("group_notification")
            msgs.append(entry if isinstance(entry, str) else "")

    df["user"]    = users
    df["message"] = msgs
    df.drop(columns=["user_message"], inplace=True)

    # ── Time-derived columns (needed by helper.py) ────────────────────────────
    df["only_date"] = df["date"].dt.date
    df["year"]      = df["date"].dt.year
    df["month_num"] = df["date"].dt.month
    df["month"]     = df["date"].dt.month_name()
    df["day"]       = df["date"].dt.day
    df["day_name"]  = df["date"].dt.day_name()
    df["hour"]      = df["date"].dt.hour
    df["minute"]    = df["date"].dt.minute

    return df
