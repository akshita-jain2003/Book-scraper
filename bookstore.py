
import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="📚 BookFindr - Smart Book Explorer",
    layout="centered"
)

conn = sqlite3.connect("books.db")

df = pd.read_sql_query("SELECT * FROM books", conn)

conn.close()

if df.empty:
    st.error("No books found in the database. Please run scrape.py first.")
    st.stop()

def search_books(price_limit, rating):

    conn = sqlite3.connect("books.db")

    query = """
        SELECT *
        FROM books
        WHERE Price <= ?
        AND Rating >= ?
        ORDER BY Price ASC
    """

    filtered = pd.read_sql_query(
        query,
        conn,
        params=(price_limit, rating)
    )

    conn.close()

    return filtered


st.sidebar.header("🎯 Find Your Next Favorite Book")

with st.sidebar.form("filters"):

    price_limit = st.slider(
        "💰 Max Price (₹):",
        0,
        int(df["Price"].max()),
        min(30, int(df["Price"].max()))
    )

    rating = st.selectbox(
        "⭐ Minimum Rating:",
        [0, 1, 2, 3, 4, 5],
        index=3
    )


    submitted = st.form_submit_button("🔍 Search Books")



st.markdown(
    "<h1 style='text-align:center;'>📖 Welcome to BookFindr</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;'>Find books based on price and ratings — now with images! 📸</p>",
    unsafe_allow_html=True
)

st.markdown("---")



if submitted:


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


        st.download_button(
            "⬇️ Download Filtered Books",
            filtered.to_csv(index=False),
            "filtered_books.csv",
            "text/csv"
        )

  

        st.subheader("📈 Price Distribution")

        st.bar_chart(filtered["Price"])

        st.subheader("📖 Available Books")

        for _, row in filtered.iterrows():

     
            stars = "⭐" * int(row["Rating"])

            
            with st.container(border=True):

                col1, col2 = st.columns([1, 3])

                with col1:

                    st.image(
                        row["Image_URL"],
                        width=100
                    )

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

    st.info(
        "👈 Use the sidebar to filter by price and rating, "
        "then click Search Books."
    )
