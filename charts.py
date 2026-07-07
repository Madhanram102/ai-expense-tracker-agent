import matplotlib.pyplot as plt


# ------------------------------
# Pie Chart
# ------------------------------
def category_chart(df):

    category = df.groupby("Category")["Amount"].sum()

    fig, ax = plt.subplots(figsize=(5,5))

    ax.pie(
        category,
        labels=category.index,
        autopct="%1.1f%%",
        startangle=90
    )

    ax.set_title("Category Wise Expense")

    return fig


# ------------------------------
# Bar Chart
# ------------------------------
def bar_chart(df):

    category = df.groupby("Category")["Amount"].sum()

    fig, ax = plt.subplots(figsize=(6,4))

    ax.bar(category.index, category.values)

    ax.set_title("Category Comparison")

    ax.set_ylabel("Amount (₹)")

    return fig


# ------------------------------
# Daily Expense Trend
# ------------------------------
def daily_chart(df):

    daily = df.groupby("Date")["Amount"].sum()

    fig, ax = plt.subplots(figsize=(8,4))

    ax.plot(
        daily.index,
        daily.values,
        marker="o"
    )

    ax.set_title("Daily Expense Trend")

    ax.set_xlabel("Date")

    ax.set_ylabel("Amount (₹)")

    plt.xticks(rotation=30)

    return fig


# ------------------------------
# Monthly Expense
# ------------------------------
def monthly_chart(df):

    temp = df.copy()

    temp["Date"] = temp["Date"].astype("datetime64[ns]")

    temp["Month"] = temp["Date"].dt.strftime("%b %Y")

    monthly = temp.groupby("Month")["Amount"].sum()

    fig, ax = plt.subplots(figsize=(8,4))

    ax.bar(
        monthly.index,
        monthly.values
    )

    ax.set_title("Monthly Expense")

    ax.set_ylabel("Amount (₹)")

    plt.xticks(rotation=30)

    return fig