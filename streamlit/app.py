import streamlit as st
import snowflake.connector
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="FPL Captain Picker",
    page_icon="⚽",
    layout="wide"
)

@st.cache_resource
def get_connection():
    return snowflake.connector.connect(
        account=st.secrets["snowflake"]["account"],
        user=st.secrets["snowflake"]["user"],
        password=st.secrets["snowflake"]["password"],
        database="fpl_db",
        schema="dev",
        warehouse="COMPUTE_WH"
    )

@st.cache_data(ttl=3600)
def load_captain_picks():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT 
            display_name,
            team_name,
            position_name,
            price,
            form,
            xgi_per90,
            ownership_pct,
            fixture_difficulty,
            home_away,
            next_gameweek,
            captain_score
        FROM mart_captain_picks
        ORDER BY captain_score DESC
    """, conn)
    conn.close()
    return df

# Header
st.title("⚽ FPL Captain Picker")
st.markdown("### Gameweek Captain Recommendations")
st.caption("Captain score combines form, xGI per 90, fixture difficulty, position and ownership. Use as a guide, not a guarantee.")

# Load data
df = load_captain_picks()

# Top metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Top Captain", df.iloc[0]['DISPLAY_NAME'])
col2.metric("Team", df.iloc[0]['TEAM_NAME'])
col3.metric("Fixture", f"{df.iloc[0]['HOME_AWAY']} (Diff: {df.iloc[0]['FIXTURE_DIFFICULTY']})")
col4.metric("Captain Score", df.iloc[0]['CAPTAIN_SCORE'])

st.divider()

# Filters
col1, col2 = st.columns(2)
with col1:
    position_filter = st.multiselect(
        "Filter by position",
        options=["Forward", "Midfielder", "Defender"],
        default=["Forward", "Midfielder"]
    )
with col2:
    max_price = st.slider("Max price (£)", 4.0, 15.0, 15.0, 0.5)

# Apply filters
filtered_df = df[
    (df['POSITION_NAME'].isin(position_filter)) &
    (df['PRICE'] <= max_price)
].head(20)

# Captain picks table
st.subheader("🏆 Top Captain Picks")
st.dataframe(
    filtered_df[[
        'DISPLAY_NAME', 'TEAM_NAME', 'POSITION_NAME',
        'PRICE', 'FORM', 'XGI_PER90', 'OWNERSHIP_PCT',
        'FIXTURE_DIFFICULTY', 'HOME_AWAY', 'CAPTAIN_SCORE'
    ]].rename(columns={
        'DISPLAY_NAME': 'Player',
        'TEAM_NAME': 'Team',
        'POSITION_NAME': 'Position',
        'PRICE': 'Price',
        'FORM': 'Form',
        'XGI_PER90': 'xGI/90',
        'OWNERSHIP_PCT': 'Ownership %',
        'FIXTURE_DIFFICULTY': 'Difficulty',
        'HOME_AWAY': 'H/A',
        'CAPTAIN_SCORE': 'Score'
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()

# Bar chart
st.subheader("📊 Captain Score Comparison")
fig = px.bar(
    filtered_df.head(10),
    x='DISPLAY_NAME',
    y='CAPTAIN_SCORE',
    color='POSITION_NAME',
    hover_data=['TEAM_NAME', 'FORM', 'XGI_PER90', 'FIXTURE_DIFFICULTY'],
    labels={
        'DISPLAY_NAME': 'Player',
        'CAPTAIN_SCORE': 'Captain Score',
        'POSITION_NAME': 'Position'
    },
    title='Top 10 Captain Picks by Score'
)
fig.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# Scatter plot
st.subheader("🔍 Form vs xGI per 90")
fig2 = px.scatter(
    filtered_df,
    x='FORM',
    y='XGI_PER90',
    size='CAPTAIN_SCORE',
    color='POSITION_NAME',
    hover_name='DISPLAY_NAME',
    hover_data=['TEAM_NAME', 'PRICE', 'OWNERSHIP_PCT'],
    labels={
        'FORM': 'Form',
        'XGI_PER90': 'xGI per 90',
        'POSITION_NAME': 'Position'
    },
    title='Form vs xGI per 90 (bubble size = captain score)'
)
st.plotly_chart(fig2, use_container_width=True)

st.caption("Data sourced from the FPL API. Refreshed daily.")
