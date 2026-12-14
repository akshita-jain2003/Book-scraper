
import streamlit as st
import pandas as pd
import sqlite3

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="📚 BookFindr - Smart Book Explorer",
    layout="centered"
)


# --------------------------------------------------
# 2. CONNECT TO SQLITE DATABASE
# --------------------------------------------------

# Connect to SQLite database
conn = sqlite3.connect("books.db")

# Fetch all book records from SQL table
df = pd.read_sql_query("SELECT * FROM books", conn)

# Close database connection
conn.close()


# Check whether database contains records
if df.empty:
    st.error("No books found in the database. Please run scrape.py first.")
    st.stop()


# --------------------------------------------------
# 3. FUNCTION TO FETCH FILTERED BOOKS USING SQL
# --------------------------------------------------

def search_books(price_limit, rating):

    # Connect to SQLite database
    conn = sqlite3.connect("books.db")

    # SQL query to filter books by price and rating
    query = """
        SELECT *
        FROM books
        WHERE Price <= ?
        AND Rating >= ?
        ORDER BY Price ASC
    """

    # Execute SQL query with parameter values
    filtered = pd.read_sql_query(
        query,
        conn,
        params=(price_limit, rating)
    )

    # Close database connection
    conn.close()

    # Return filtered records
    return filtered


# --------------------------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("🎯 Find Your Next Favorite Book")

with st.sidebar.form("filters"):

    # Maximum price filter
    price_limit = st.slider(
        "💰 Max Price (₹):",
        0,
        int(df["Price"].max()),
        min(30, int(df["Price"].max()))
    )

    # Minimum rating filter
    rating = st.selectbox(
        "⭐ Minimum Rating:",
        [0, 1, 2, 3, 4, 5],
        index=3
    )

    # Search button
    submitted = st.form_submit_button("🔍 Search Books")


# --------------------------------------------------
# 5. MAIN DASHBOARD HEADER
# --------------------------------------------------

st.markdown(
    "<h1 style='text-align:center;'>📖 Welcome to BookFindr</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;'>Find books based on price and ratings — now with images! 📸</p>",
    unsafe_allow_html=True
)

st.markdown("---")


# --------------------------------------------------
# 6. SEARCH AND DISPLAY FILTERED BOOKS
# --------------------------------------------------

if submitted:

    # Fetch matching books using SQL
    filtered = search_books(price_limit, rating)

    st.markdown(
        f"### 📚 Books under ₹{price_limit} with ⭐ {rating}+ rating"
    )

    if filtered.empty:

        st.warning(
            "🙁 No books match your filters. Try adjusting them."
        )

    else:

        st.success(f"Found {len(filtered)} matching books!")

        # --------------------------------------
        # 7. KPI METRICS
        # --------------------------------------

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "📚 Books Found",
                len(filtered)
            )

        with col2:
            st.metric(
                "💰 Average Price",
                f"₹{filtered['Price'].mean():.2f}"
            )

        with col3:
            st.metric(
                "⭐ Highest Rating",
                int(filtered["Rating"].max())
            )

        # --------------------------------------
        # 8. DOWNLOAD FILTERED BOOKS
        # --------------------------------------

        st.download_button(
            "⬇️ Download Filtered Books",
            filtered.to_csv(index=False),
            "filtered_books.csv",
            "text/csv"
        )

        # --------------------------------------
        # 9. PRICE DISTRIBUTION CHART
        # --------------------------------------

        st.subheader("📈 Price Distribution")

        st.bar_chart(filtered["Price"])

        # --------------------------------------
        # 10. DISPLAY BOOK CARDS
        # --------------------------------------

        st.subheader("📖 Available Books")

        for _, row in filtered.iterrows():

            # Generate rating stars
            stars = "⭐" * int(row["Rating"])

            # Create a bordered book card
            with st.container(border=True):

                # Create two columns
                col1, col2 = st.columns([1, 3])

                # Display book image
                with col1:

                    st.image(
                        row["Image_URL"],
                        width=100
                    )

                # Display book details
                with col2:

                    st.markdown(f"**{row['Title']}**")

                    st.markdown(
                        f"💸 **Price:** ₹{row['Price']}"
                    )

                    st.markdown(
                        f"⭐ **Rating:** {stars}"
                    )

                    st.caption(
                        f"Availability: {row['Availability']}"
                    )

else:

    # Display initial instruction
    st.info(
        "👈 Use the sidebar to filter by price and rating, "
        "then click Search Books."
    )
