
from database import (
    create_database,
    register_user,
    login_user,
    add_expense,
    get_expenses,
    create_income_table,
    set_income,
    get_income,
    create_budget_table,
    set_budget,
    get_budgets
)

create_database()
create_income_table()
create_budget_table()
import streamlit as st
import pandas as pd
from datetime import date

from database import (
    create_database,
    register_user,
    login_user,
    add_expense,
    get_expenses
)

from charts import category_chart, bar_chart

# ----------------------------
# Create Database
# ----------------------------
create_database()

# ----------------------------
# Page Configuration
# ----------------------------
st.set_page_config(
    page_title="AI Expense Tracker Agent",
    page_icon="💰",
    layout="wide"
)

# ----------------------------
# Session State
# ----------------------------
if "user" not in st.session_state:
    st.session_state.user = None

st.title("💰 AI Expense Tracker Agent")

# =====================================================
# LOGIN / REGISTER
# =====================================================

if st.session_state.user is None:

    menu = ["Login", "Register"]
    choice = st.sidebar.selectbox("Menu", menu)

    # ---------------- Register ----------------
    if choice == "Register":

        st.subheader("📝 Create Account")

        name = st.text_input("Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Register"):
            if register_user(name, email, password):
                st.success("Registration Successful ✅")
            else:
                st.error("Email already exists")

    # ---------------- Login ----------------
    else:

        st.subheader("🔐 Login")

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(email, password)

            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid Email or Password")

# =====================================================
# DASHBOARD
# =====================================================

else:

    st.sidebar.success(f"Welcome {st.session_state.user[1]} 👋")

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()
        st.sidebar.divider()
    st.sidebar.subheader("🎯 Set Category Budgets")

    categories_list = [
        "Food", "Travel", "Shopping", "Bills",
        "Entertainment", "Education", "Medical", "Other"
    ]

    current_month = date.today().strftime("%Y-%m")
    existing_budgets = get_budgets(st.session_state.user[0], current_month)

    with st.sidebar.form("budget_form"):
        st.caption(f"For {date.today().strftime('%B %Y')}")

        budget_inputs = {}
        for cat in categories_list:
            budget_inputs[cat] = st.number_input(
                cat,
                min_value=0.0,
                value=float(existing_budgets.get(cat, 0.0)),
                step=100.0,
                key=f"budget_{cat}"
            )

        if st.form_submit_button("💾 Save Budgets", use_container_width=True):
            for cat, limit in budget_inputs.items():
                if limit > 0:
                    set_budget(st.session_state.user[0], current_month, cat, limit)
            st.sidebar.success("✅ Budgets Updated!")
            st.rerun()
        # ----------------------------
    # Monthly Income Section
    # ----------------------------
    st.header("💵 Monthly Income")

    current_month = date.today().strftime("%Y-%m")
    existing_income = get_income(st.session_state.user[0], current_month)

    col1, col2 = st.columns([3, 1])

    with col1:
        income_input = st.number_input(
            f"Income for {date.today().strftime('%B %Y')} (₹)",
            min_value=0.0,
            value=float(existing_income),
            step=500.0
        )

    with col2:
        st.write("")
        st.write("")
        if st.button("💾 Save Income", use_container_width=True):
            set_income(st.session_state.user[0], current_month, income_input)
            st.success("✅ Income Updated!")
            st.rerun()

    st.divider()

    st.header("➕ Add Expense")

    expense_date = st.date_input("Date", date.today())

    # ----------------------------
    # Session state to hold multiple items
    # ----------------------------
    if "expense_items" not in st.session_state:
        st.session_state.expense_items = [{"description": "", "amount": 0.0, "category": "Food"}]

    st.subheader("🧾 Add Items")

    categories_list = [
        "Food", "Travel", "Shopping", "Bills",
        "Entertainment", "Education", "Medical", "Other"
    ]

    # ----------------------------
    # Render each item row
    # ----------------------------
    for i, item in enumerate(st.session_state.expense_items):

        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

        with col1:
            item["description"] = st.text_input(
                "Description",
                value=item["description"],
                key=f"desc_{i}",
                placeholder="e.g. Milk, Bread"
            )

        with col2:
            item["amount"] = st.number_input(
                "Amount (₹)",
                value=float(item["amount"]),
                min_value=0.0,
                step=10.0,
                key=f"amt_{i}"
            )

        with col3:
            item["category"] = st.selectbox(
                "Category",
                categories_list,
                index=categories_list.index(item["category"]),
                key=f"cat_{i}"
            )

        with col4:
            st.write("")
            st.write("")
            if st.button("🗑️", key=f"del_{i}") and len(st.session_state.expense_items) > 1:
                st.session_state.expense_items.pop(i)
                st.rerun()

    # ----------------------------
    # Buttons: Add Row / Save All
    # ----------------------------
    col_a, col_b = st.columns([1, 1])

    with col_a:
        if st.button("➕ Add Another Item", use_container_width=True):
            st.session_state.expense_items.append(
                {"description": "", "amount": 0.0, "category": "Food"}
            )
            st.rerun()

    with col_b:
        if st.button("💾 Save All Expenses", type="primary", use_container_width=True):

            valid_items = [
                item for item in st.session_state.expense_items
                if item["description"].strip() != "" and item["amount"] > 0
            ]

            if not valid_items:
                st.warning("⚠️ Please add at least one valid item (description + amount).")
            else:
                for item in valid_items:
                    add_expense(
                        st.session_state.user[0],
                        str(expense_date),
                        item["description"],
                        item["amount"],
                        item["category"]
                    )

                st.success(f"✅ {len(valid_items)} Expense(s) Saved Successfully!")
                st.session_state.expense_items = [{"description": "", "amount": 0.0, "category": "Food"}]
                st.rerun()

    if st.button("Save Expense"):

        if description.strip() == "":
            st.warning("Please enter description.")

        elif amount <= 0:
            st.warning("Amount should be greater than 0.")

        else:
            add_expense(
                st.session_state.user[0],
                str(expense_date),
                description,
                amount,
                category
            )

            st.success("✅ Expense Saved Successfully!")
            st.rerun()
            # ----------------------------
    # Income vs Expense Summary
    # ----------------------------
    monthly_income = get_income(st.session_state.user[0], current_month)

    all_expenses = get_expenses(st.session_state.user[0])

    if all_expenses:
        temp_df = pd.DataFrame(all_expenses, columns=["Date", "Description", "Amount", "Category"])
        temp_df["Date"] = pd.to_datetime(temp_df["Date"])
        this_month_expense = temp_df[
            temp_df["Date"].dt.strftime("%Y-%m") == current_month
        ]["Amount"].sum()
    else:
        this_month_expense = 0.0

    balance = monthly_income - this_month_expense

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("💵 Monthly Income", f"₹{monthly_income:,.2f}")

    with col2:
        st.metric("💸 Spent This Month", f"₹{this_month_expense:,.2f}")

    with col3:
        st.metric(
            "💰 Balance Remaining",
            f"₹{balance:,.2f}",
            delta=f"{'Under Budget' if balance >= 0 else 'Over Budget'}",
            delta_color="normal" if balance >= 0 else "inverse"
        )
        # ----------------------------
    # Budget Warnings
    # ----------------------------
    budgets = get_budgets(st.session_state.user[0], current_month)

    if budgets and all_expenses:
        temp_df["Month"] = temp_df["Date"].dt.strftime("%Y-%m")
        this_month_df = temp_df[temp_df["Month"] == current_month]
        category_spend = this_month_df.groupby("Category")["Amount"].sum()

        alerts = []
        for cat, limit in budgets.items():
            spent = category_spend.get(cat, 0.0)
            if spent > limit:
                alerts.append((cat, spent, limit, "over"))
            elif spent > 0.8 * limit:
                alerts.append((cat, spent, limit, "near"))

        if alerts:
            st.subheader("⚠️ Budget Alerts")
            for cat, spent, limit, status in alerts:
                if status == "over":
                    st.error(f"🔴 **{cat}**: ₹{spent:,.2f} spent, budget was ₹{limit:,.2f} — over by ₹{spent - limit:,.2f}!")
                else:
                    st.warning(f"🟡 **{cat}**: ₹{spent:,.2f} spent, close to ₹{limit:,.2f} limit.")

            st.divider()

    st.divider()

    st.header("📋 Expense History")

    expenses = get_expenses(st.session_state.user[0])

    if expenses:

        df = pd.DataFrame(
            expenses,
            columns=[
                "Date",
                "Description",
                "Amount",
                "Category"
            ]
        )
        st.dataframe(df)

        col1, col2 = st.columns(2)

        with col1:
            st.pyplot(category_chart(df))

        with col2:
            st.pyplot(bar_chart(df))

        st.divider()
        st.subheader("📈 Daily Expense Trend")

        daily_df = df.groupby("Date")["Amount"].sum().reset_index()
        st.line_chart(
            daily_df.set_index("Date")
        )

    else:
        st.info("No expenses added yet.")