import streamlit as st
import fastf1
import pandas as pd
import plotly.express as px
import os

# Create cache directory if it doesn't exist to speed up fastf1 queries
cache_dir = 'f1_cache'
if not os.path.exists(cache_dir):
    os.makedirs(cache_dir)
fastf1.Cache.enable_cache(cache_dir)

st.set_page_config(page_title="Grid Rivals F1 Fantasy", layout="wide")

# Custom F1 Dark Theme CSS
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Outfit:wght@300;400;500;600;700&display=swap');

    /* Global styling */
    .stApp {
        background-color: #0d0f12 !important;
        background-image: radial-gradient(circle at 50% 50%, #161a22 0%, #0d0f12 100%) !important;
        color: #e0e0e0 !important;
        font-family: 'Outfit', sans-serif !important;
    }
    
    /* Headings */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Orbitron', sans-serif !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        letter-spacing: 0.5px !important;
    }
    
    /* Main Title Styling */
    .main-title-container {
        padding: 20px 0px 10px 0px;
        margin-bottom: 20px;
        border-bottom: 3px solid #ff1801;
    }
    
    .main-title {
        font-family: 'Orbitron', sans-serif !important;
        font-size: 2.8rem !important;
        font-weight: 900 !important;
        color: #ffffff !important;
        text-transform: uppercase;
        margin: 0;
        letter-spacing: 2px !important;
        display: inline-block;
    }
    
    .main-subtitle {
        font-size: 1.1rem;
        color: #ff1801;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 3px;
        margin-top: 5px;
    }

    /* Sidebar Custom styling */
    section[data-testid="stSidebar"] {
        background-color: #0e1117 !important;
        border-right: 1px solid rgba(255, 24, 1, 0.2) !important;
    }
    
    section[data-testid="stSidebar"] .stSelectbox label {
        font-family: 'Orbitron', sans-serif !important;
        color: #ffffff !important;
        font-size: 0.9rem !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }

    /* Strategy / Info Card */
    .strategy-card {
        background: linear-gradient(135deg, rgba(255, 24, 1, 0.08) 0%, rgba(18, 22, 31, 0.8) 100%);
        border: 1px solid rgba(255, 24, 1, 0.15);
        border-left: 5px solid #ff1801;
        padding: 18px;
        border-radius: 8px;
        margin-bottom: 20px;
        color: #e0e0e0;
    }
    
    .strategy-card h4 {
        color: #ff1801 !important;
        margin-top: 0;
        margin-bottom: 10px;
        font-family: 'Orbitron', sans-serif !important;
        text-transform: uppercase;
        font-size: 1.1rem;
        letter-spacing: 1px;
    }

    .info-card {
        background: rgba(18, 22, 31, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-left: 4px solid #00bfff;
        padding: 15px;
        border-radius: 6px;
        margin-bottom: 15px;
        font-size: 0.95rem;
    }
    
    .info-card h4 {
        color: #00bfff !important;
        margin-top: 0;
        margin-bottom: 8px;
        font-family: 'Orbitron', sans-serif !important;
        text-transform: uppercase;
        font-size: 1rem;
    }

    /* Tabs override */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: transparent;
        border-bottom: 2px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 0px;
    }

    .stTabs [data-baseweb="tab"] {
        font-family: 'Orbitron', sans-serif !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        color: #a0a0a0 !important;
        background-color: #12161f !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-bottom: none !important;
        border-radius: 6px 6px 0px 0px !important;
        padding: 12px 24px !important;
        transition: all 0.3s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        color: #ffffff !important;
        border-color: rgba(255, 24, 1, 0.4) !important;
    }

    .stTabs [aria-selected="true"] {
        background-color: #ff1801 !important;
        color: #ffffff !important;
        border-color: #ff1801 !important;
        box-shadow: 0 -4px 10px rgba(255, 24, 1, 0.2);
    }
    
    /* Table Styling overrides */
    div[data-testid="stDataFrame"] {
        background-color: #12161f !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2) !important;
        padding: 5px;
    }

    /* Custom subtitles */
    .section-header {
        font-size: 1.4rem;
        margin-top: 20px;
        margin-bottom: 10px;
        border-left: 4px solid #ff1801;
        padding-left: 10px;
        text-transform: uppercase;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# Header HTML
st.markdown(
    """
    <div class="main-title-container">
        <div class="main-title">🏁 Grid Rivals F1 Fantasy</div>
        <div class="main-subtitle">Practice Session Pace & Strategy Analyzer</div>
    </div>
    """,
    unsafe_allow_html=True
)

# Sidebar - Settings
st.sidebar.header("Race Selection")
current_year = 2026
years = list(range(2022, current_year + 1))
year = st.sidebar.selectbox("Year", years, index=len(years)-1)

try:
    schedule = fastf1.get_event_schedule(year)
    # Filter out testing by ensuring RoundNumber > 0
    schedule = schedule[schedule['RoundNumber'] > 0]
    
    if schedule.empty:
        st.warning(f"No schedule data available for {year}.")
        st.stop()
        
    # Build list of options: "Round X: Event Name"
    round_options = [f"Round {row['RoundNumber']}: {row['EventName']}" for _, row in schedule.iterrows()]
    selected_option = st.sidebar.selectbox("Select Race", round_options, index=0)
    
    # Extract round number from chosen option
    round_num = int(selected_option.split(":")[0].replace("Round", "").strip())
    
    # Get specific event
    event = schedule[schedule['RoundNumber'] == round_num].iloc[0]
    event_name = event['EventName']
    
    # Determine if Sprint weekend
    is_sprint = False
    for i in range(1, 6):
        for col in [f'Session{i}', f'Session{i}Name']:
            if col in event.index:
                val = str(event[col])
                if 'Sprint' in val:
                    is_sprint = True
    
    # Fallback to EventFormat column if present (newer fastf1 versions)
    if 'EventFormat' in event.index and str(event['EventFormat']).lower() == 'sprint':
        is_sprint = True
        
    # Logic: If Sprint weekend, FP1 is the only practice before Parc Fermé
    # If Standard weekend, FP3 captures late qualifying and race sim
    session_name = 'FP1' if is_sprint else 'FP3'
    format_name = 'Sprint Weekend' if is_sprint else 'Standard Weekend'
    
    st.markdown(
        f"""
        <div style="background-color: rgba(18, 22, 31, 0.5); padding: 15px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.05); margin-bottom: 20px;">
            <span style="font-family: 'Orbitron', sans-serif; font-size: 1.3rem; font-weight: 700; color: #ffffff;">🏁 {event_name}</span>
            <span style="background-color: {'#ff1801' if is_sprint else '#00bfff'}; color: white; padding: 3px 8px; border-radius: 4px; font-size: 0.8rem; font-weight: bold; margin-left: 10px; text-transform: uppercase; font-family: 'Orbitron', sans-serif;">{format_name}</span>
            <div style="font-size: 0.95rem; color: #a0a0a0; margin-top: 8px;">
                Target Session: <strong style="color: #ffffff;">{session_name}</strong> <em>(Best representation of true pace before Parc Fermé)</em>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

except Exception as e:
    st.error(f"Error loading event schedule: {e}")
    st.stop()

# --------------------------
# Load Session Data
# --------------------------
try:
    with st.spinner(f"Loading {session_name} data from fastf1... This might take a moment if it's not cached."):
        session = fastf1.get_session(year, round_num, session_name)
        session.load(telemetry=False, weather=False, messages=False)
        laps = session.laps

    # Check if laps data is valid
    if laps.empty:
        st.warning(f"No lap data available for {session_name}. It might not have happened yet or was cancelled.")
        st.stop()

    # Insight callout for Grid Rivals strategy in the sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        """
        <div class="strategy-card">
            <h4>💡 Grid Rivals Strategy</h4>
            <p><strong>Qualifying Talent Driver (&lt;$18M):</strong> Look for drivers close to the front-runners on the <strong>SOFT</strong> compound. They receive a <strong>2x multiplier</strong>, which yields massive points if they progress to Q3.</p>
            <p><strong>Race Overtake Monsters:</strong> Target drivers with strong, consistent long-run pace (low <strong>Median Lap</strong> and low <strong>Std Dev</strong>) who qualified lower. They will generate huge <strong>positions gained</strong> points.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # --------------------------
    # Metric 1: Qualifying Pace (Best Laps by Compound)
    # --------------------------
    # Filter laps for dry compounds and pick quick laps
    dry_laps = laps[laps['Compound'].isin(['SOFT', 'MEDIUM', 'HARD'])].pick_quicklaps()
    
    if not dry_laps.empty:
        # Group by driver and compound to find the fastest lap
        quali_pace_raw = dry_laps.groupby(['Driver', 'Compound'])['LapTime'].min().reset_index()
        quali_pace_raw = quali_pace_raw.dropna(subset=['LapTime'])
        quali_pace_raw['LapTime (s)'] = quali_pace_raw['LapTime'].dt.total_seconds()
        
        # Pivot so we get columns: Driver, SOFT, MEDIUM, HARD
        quali_pace = quali_pace_raw.pivot(index='Driver', columns='Compound', values='LapTime (s)')
        
        # Order columns logically
        cols_order = [c for c in ['SOFT', 'MEDIUM', 'HARD'] if c in quali_pace.columns]
        quali_pace = quali_pace[cols_order]
        
        # Sort by the softest compound available for sorting
        sort_col = 'SOFT' if 'SOFT' in quali_pace.columns else (quali_pace.columns[0] if not quali_pace.empty else None)
        if sort_col:
            quali_pace = quali_pace.sort_values(sort_col, na_position='last')
            
        # Format function for times
        def format_time(val):
            if pd.isnull(val):
                return "-"
            return f"{int(val // 60):02d}:{val % 60:06.3f}"
            
        styled_quali = quali_pace.style
        fmt_dict = {col: format_time for col in quali_pace.columns}
        styled_quali = styled_quali.format(fmt_dict)
        
        # Highlight functions for each column
        def highlight_min_soft(s):
            is_min = s == s.min()
            return ['background-color: rgba(255, 24, 1, 0.25); color: #FF4D4D; font-weight: bold; border-left: 3px solid #FF1801;' if v else '' for v in is_min]
            
        def highlight_min_medium(s):
            is_min = s == s.min()
            return ['background-color: rgba(255, 215, 0, 0.2); color: #FFD700; font-weight: bold; border-left: 3px solid #FFD700;' if v else '' for v in is_min]
            
        def highlight_min_hard(s):
            is_min = s == s.min()
            return ['background-color: rgba(240, 240, 240, 0.2); color: #FFFFFF; font-weight: bold; border-left: 3px solid #FFFFFF;' if v else '' for v in is_min]
        
        if 'SOFT' in quali_pace.columns:
            styled_quali = styled_quali.apply(highlight_min_soft, subset=['SOFT'], axis=0)
        if 'MEDIUM' in quali_pace.columns:
            styled_quali = styled_quali.apply(highlight_min_medium, subset=['MEDIUM'], axis=0)
        if 'HARD' in quali_pace.columns:
            styled_quali = styled_quali.apply(highlight_min_hard, subset=['HARD'], axis=0)
    else:
        quali_pace = pd.DataFrame()

    # --------------------------
    # Metric 2: Race Pace (Long Runs)
    # --------------------------
    race_pace_data = []
    
    for driver in laps['Driver'].unique():
        driver_laps = laps[laps['Driver'] == driver]
        
        for stint in driver_laps['Stint'].unique():
            stint_laps = driver_laps[driver_laps['Stint'] == stint]
            
            # Require at least 5 consecutive laps to count as a long stint (filters in/out laps, short warmups)
            if len(stint_laps) >= 5:
                stint_quick = stint_laps.pick_quicklaps()
                
                # Ensure we have enough laps after dropping slow/aborted laps to calculate std dev
                if len(stint_quick) >= 3:
                    median_time = stint_quick['LapTime'].dt.total_seconds().median()
                    std_time = stint_quick['LapTime'].dt.total_seconds().std()
                    
                    compound = stint_quick['Compound'].iloc[0] if pd.notnull(stint_quick['Compound'].iloc[0]) else 'Unknown'
                    
                    race_pace_data.append({
                        'Driver': driver,
                        'Compound': compound,
                        'Stint': int(stint) if pd.notnull(stint) else stint,
                        'Stint Length': len(stint_laps),
                        'Quick Laps Count': len(stint_quick),
                        'Median Lap (s)': median_time,
                        'Std Dev (s)': std_time
                    })
                    
    race_pace_df = pd.DataFrame(race_pace_data)
    if not race_pace_df.empty:
        race_pace_df = race_pace_df.sort_values('Median Lap (s)').reset_index(drop=True)
        race_pace_df['Median Lap Formatted'] = race_pace_df['Median Lap (s)'].apply(
            lambda x: f"{int(x // 60):02d}:{x % 60:06.3f}" if pd.notnull(x) else ""
        )
        race_pace_df['Std Dev (s)'] = race_pace_df['Std Dev (s)'].round(3)

    # --------------------------
    # Streamlit UI & Visualizations
    # --------------------------
    tab1, tab2, tab3 = st.tabs(["🏎️ Qualifying Pace (Single Laps)", "🔄 Race Pace (Long Runs)", "👥 Teammate Battles"])
    
    with tab1:
        st.markdown(
            """
            <div class="info-card">
                <h4>💡 How to use Qualifying Pace for F1 Fantasy</h4>
                <ul style="margin-bottom: 0px; padding-left: 20px;">
                    <li><strong>Talent Driver Selection (under $18M):</strong> Look for drivers who are close in pace to the top teams on the <strong>SOFT</strong> compound. They receive a <strong>2x multiplier</strong>, which yields massive points if they progress to Q3.</li>
                    <li><strong>Teammate Head-to-Head:</strong> Compare teammates directly. The driver with the faster soft-tire time is highly likely to qualify ahead, earning critical head-to-head bonus points.</li>
                    <li><strong>Compound Versatility:</strong> Check times on <strong>MEDIUM</strong> or <strong>HARD</strong> tires to see who has strong secondary pace if track temperatures drop or if they need to progress through Q1/Q2 on harder compounds.</li>
                </ul>
                <div style="margin-top: 10px; font-size: 0.85rem; color: #ff1801; font-weight: bold;">
                    🔥 The fastest lap time recorded for each tire compound is highlighted in the table below.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if not quali_pace.empty:
            st.dataframe(styled_quali, use_container_width=True)
        else:
            st.warning("No valid dry compound laps (SOFT, MEDIUM, HARD) recorded in this session.")
            
    with tab2:
        st.markdown(
            """
            <div class="info-card" style="border-left-color: #00ff80;">
                <h4 style="color: #00ff80 !important;">💡 How to use Race Pace for F1 Fantasy</h4>
                <ul style="margin-bottom: 0px; padding-left: 20px;">
                    <li><strong>Overtake Monsters:</strong> Look for drivers high on this list (low Median Lap times) but who historically qualify lower down the grid. These drivers will move forward during the race, capturing huge <strong>positions gained points</strong>.</li>
                    <li><strong>Tire Degradation (Std Dev):</strong> A <strong>low Standard Deviation</strong> indicates a driver is highly consistent and their tire wear is low. They can run longer stints and maintain pace, making them safe bets for clean races. A high Standard Deviation suggests tire drop-off or inconsistent pace.</li>
                    <li><strong>Tire Choice Strategy:</strong> Compare the median pace between compounds. If the difference between Medium and Hard pace is small, drivers running Hard tires will have a massive strategic advantage during the race.</li>
                </ul>
                <div style="margin-top: 10px; font-size: 0.85rem; color: #00ff80; font-weight: bold;">
                    🟢 The stint with the absolute fastest Median Lap Time is highlighted in green. 
                    🔵 The stint with the lowest Standard Deviation (highest consistency) is highlighted in blue.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        if not race_pace_df.empty:
            # Reorder columns for display
            display_cols = ['Driver', 'Compound', 'Stint Length', 'Quick Laps Count', 'Median Lap Formatted', 'Std Dev (s)']
            
            # Create a styled version of race_pace_df
            styled_race = race_pace_df[display_cols].style
            
            def highlight_min_median(s):
                is_min = race_pace_df['Median Lap (s)'] == race_pace_df['Median Lap (s)'].min()
                return ['background-color: rgba(0, 255, 128, 0.25); color: #00FF80; font-weight: bold; border-left: 3px solid #00FF80;' if v else '' for v in is_min]
                
            def highlight_min_std(s):
                is_min = race_pace_df['Std Dev (s)'] == race_pace_df['Std Dev (s)'].min()
                return ['background-color: rgba(0, 191, 255, 0.25); color: #00BFFF; font-weight: bold; border-left: 3px solid #00BFFF;' if v else '' for v in is_min]
                
            styled_race = styled_race.apply(highlight_min_median, subset=['Median Lap Formatted'], axis=0)
            styled_race = styled_race.apply(highlight_min_std, subset=['Std Dev (s)'], axis=0)
            
            st.dataframe(styled_race, use_container_width=True)
            
            st.markdown("---")
            st.markdown('<div class="section-header">📊 Head-to-Head Telemetry Comparison</div>', unsafe_allow_html=True)
            
            st.markdown(
                """
                <div style="background-color: rgba(18, 22, 31, 0.4); padding: 12px; border-radius: 6px; font-size: 0.9rem; color: #a0a0a0; margin-bottom: 15px;">
                    <strong>Plotting Guide:</strong> Compare specific rival drivers side-by-side. Look for the slope of the line: a flat line indicates a driver has excellent tire management and consistency. An upward slope shows the lap times are getting slower (tire degradation). If two drivers have similar median pace, choose the one with the flatter line.
                </div>
                """,
                unsafe_allow_html=True
            )
            
            drivers_available = race_pace_df['Driver'].unique().tolist()
            default_drivers = drivers_available[:2] if len(drivers_available) >= 2 else drivers_available
            selected_drivers = st.multiselect("Select Drivers to Compare", drivers_available, default=default_drivers)
            
            if selected_drivers:
                plot_data = []
                for driver in selected_drivers:
                    driver_stints = race_pace_df[race_pace_df['Driver'] == driver]['Stint'].unique()
                    
                    # Get laps for the driver that belong to the identified long stints
                    driver_laps = laps[(laps['Driver'] == driver) & (laps['Stint'].isin(driver_stints))]
                    driver_quick = driver_laps.pick_quicklaps()
                    
                    for _, row in driver_quick.iterrows():
                        if pd.notnull(row['LapTime']):
                            plot_data.append({
                                'Driver': driver,
                                'Lap Number': row['LapNumber'],
                                'Lap Time (s)': row['LapTime'].total_seconds(),
                                'Compound': row['Compound'],
                                'Stint': int(row['Stint']) if pd.notnull(row['Stint']) else row['Stint']
                            })
                
                plot_df = pd.DataFrame(plot_data)
                if not plot_df.empty:
                    fig = px.line(
                        plot_df, x='Lap Number', y='Lap Time (s)', color='Driver', 
                        line_group='Stint', hover_data=['Compound'],
                        markers=True, title="Lap-by-Lap Times on Long Stints"
                    )
                    
                    fig.update_layout(
                        plot_bgcolor='rgba(18, 22, 31, 0.6)',
                        paper_bgcolor='rgba(0, 0, 0, 0)',
                        font_family='Outfit, sans-serif',
                        font_color='#e0e0e0',
                        title_font_family='Orbitron, sans-serif',
                        title_font_color='#ffffff',
                        xaxis=dict(
                            gridcolor='rgba(255, 255, 255, 0.05)',
                            zerolinecolor='rgba(255, 255, 255, 0.1)',
                            tickfont=dict(family='Outfit', color='#a0a0a0')
                        ),
                        yaxis=dict(
                            gridcolor='rgba(255, 255, 255, 0.05)',
                            zerolinecolor='rgba(255, 255, 255, 0.1)',
                            tickfont=dict(family='Outfit', color='#a0a0a0')
                        ),
                        legend=dict(
                            bgcolor='rgba(18, 22, 31, 0.8)',
                            bordercolor='rgba(255, 255, 255, 0.1)',
                            borderwidth=1
                        )
                    )
                    
                    fig.update_layout(yaxis_title="Lap Time (Seconds)", xaxis_title="Lap Number")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("Could not generate plot data for the selected drivers.")
        else:
            st.warning("No long stints (>= 5 laps) recorded in this session.")

    with tab3:
        st.markdown(
            """
            <div class="info-card" style="border-left-color: #ff5b4f;">
                <h4 style="color: #ff5b4f !important;">👥 Teammate Head-to-Head Battle Tracker</h4>
                <p style="margin-bottom: 0px;">
                    In Grid Rivals, beating a teammate in Qualifying or the Race awards critical bonus points. 
                    Below is the head-to-head comparison for each team's drivers based on their practice session performance.
                </p>
                <div style="margin-top: 10px; font-size: 0.85rem; color: #ff5b4f; font-weight: bold;">
                    👑 The winner of each head-to-head category is highlighted and marked in bold text.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Build the battle dataframe
        driver_teams = laps.groupby('Driver')['Team'].first().reset_index()
        battle_df = driver_teams.copy()
        
        # Merge qualifying pace (quali_pace has Driver as index)
        if 'quali_pace' in locals() and not quali_pace.empty:
            battle_df = battle_df.merge(quali_pace.reset_index(), on='Driver', how='left')
        else:
            for col in ['SOFT', 'MEDIUM', 'HARD']:
                battle_df[col] = None
                
        # Merge race pace
        if 'race_pace_df' in locals() and not race_pace_df.empty:
            best_stints = race_pace_df.sort_values('Median Lap (s)').groupby('Driver').first().reset_index()
            battle_df = battle_df.merge(
                best_stints[['Driver', 'Compound', 'Median Lap (s)', 'Std Dev (s)']], 
                on='Driver', 
                how='left'
            ).rename(columns={
                'Compound': 'Race Compound',
                'Median Lap (s)': 'Race Median (s)',
                'Std Dev (s)': 'Race Std Dev'
            })
        else:
            battle_df['Race Compound'] = None
            battle_df['Race Median (s)'] = None
            battle_df['Race Std Dev'] = None
            
        # Group by team
        unique_teams = sorted(battle_df['Team'].unique())
        
        # Format time string helpers
        def format_sec(val):
            if pd.isnull(val):
                return "-"
            return f"{int(val // 60):02d}:{val % 60:06.3f}"
            
        def format_std(val):
            if pd.isnull(val):
                return "-"
            return f"{val:.3f}s"
            
        # Display teammate battles as grid cards (2 columns)
        col1, col2 = st.columns(2)
        
        for idx, team in enumerate(unique_teams):
            team_drivers = battle_df[battle_df['Team'] == team].copy()
            
            # Skip if we don't have exactly 2 drivers
            if len(team_drivers) < 2:
                continue
                
            d1_row = team_drivers.iloc[0]
            d2_row = team_drivers.iloc[1]
            
            d1_code = d1_row['Driver']
            d2_code = d2_row['Driver']
            
            # Determine winners for each metric
            # Soft
            d1_soft = d1_row.get('SOFT', None)
            d2_soft = d2_row.get('SOFT', None)
            soft_winner = None
            if pd.notnull(d1_soft) and pd.notnull(d2_soft):
                soft_winner = d1_code if d1_soft < d2_soft else d2_code
            elif pd.notnull(d1_soft):
                soft_winner = d1_code
            elif pd.notnull(d2_soft):
                soft_winner = d2_code
                
            # Medium
            d1_med = d1_row.get('MEDIUM', None)
            d2_med = d2_row.get('MEDIUM', None)
            med_winner = None
            if pd.notnull(d1_med) and pd.notnull(d2_med):
                med_winner = d1_code if d1_med < d2_med else d2_code
            elif pd.notnull(d1_med):
                med_winner = d1_code
            elif pd.notnull(d2_med):
                med_winner = d2_code
                
            # Race Median
            d1_race = d1_row.get('Race Median (s)', None)
            d2_race = d2_row.get('Race Median (s)', None)
            race_winner = None
            if pd.notnull(d1_race) and pd.notnull(d2_race):
                race_winner = d1_code if d1_race < d2_race else d2_code
            elif pd.notnull(d1_race):
                race_winner = d1_code
            elif pd.notnull(d2_race):
                race_winner = d2_code
                
            # Race Consistency (lower Std Dev is better)
            d1_std = d1_row.get('Race Std Dev', None)
            d2_std = d2_row.get('Race Std Dev', None)
            consistency_winner = None
            if pd.notnull(d1_std) and pd.notnull(d2_std):
                consistency_winner = d1_code if d1_std < d2_std else d2_code
            elif pd.notnull(d1_std):
                consistency_winner = d1_code
            elif pd.notnull(d2_std):
                consistency_winner = d2_code
                
            target_col = col1 if idx % 2 == 0 else col2
            
            with target_col:
                st.markdown(
                    f"""
                    <div style="background-color: rgba(18, 22, 31, 0.7); border: 1px solid rgba(255, 255, 255, 0.05); border-top: 3px solid #ff1801; border-radius: 8px; padding: 15px; margin-bottom: 20px; box-shadow: 0 4px 10px rgba(0,0,0,0.2);">
                        <div style="font-family: 'Orbitron', sans-serif; font-size: 1.1rem; font-weight: 700; color: #ffffff; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.05); padding-bottom: 5px;">
                            🤝 {team}
                        </div>
                        <table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 0.9rem; color: #e0e0e0;">
                            <thead>
                                <tr style="border-bottom: 1px solid rgba(255,255,255,0.1); color: #a0a0a0; font-family: 'Orbitron', sans-serif;">
                                    <th style="padding: 6px 0;">Metric</th>
                                    <th style="padding: 6px; text-align: center; { 'color: #ff1801; font-weight: bold;' if soft_winner == d1_code or race_winner == d1_code else '' }">{d1_code}</th>
                                    <th style="padding: 6px; text-align: center; { 'color: #ff1801; font-weight: bold;' if soft_winner == d2_code or race_winner == d2_code else '' }">{d2_code}</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                                    <td style="padding: 8px 0; font-weight: 600;">Qualy (SOFT)</td>
                                    <td style="padding: 8px; text-align: center; { 'color: #ff4d4d; font-weight: bold; background-color: rgba(255,24,1,0.1); border-radius: 4px;' if soft_winner == d1_code else '' }">{format_sec(d1_soft)}</td>
                                    <td style="padding: 8px; text-align: center; { 'color: #ff4d4d; font-weight: bold; background-color: rgba(255,24,1,0.1); border-radius: 4px;' if soft_winner == d2_code else '' }">{format_sec(d2_soft)}</td>
                                </tr>
                                <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                                    <td style="padding: 8px 0; font-weight: 600;">Qualy (MEDIUM)</td>
                                    <td style="padding: 8px; text-align: center; { 'color: #ffd700; font-weight: bold; background-color: rgba(255,215,0,0.08); border-radius: 4px;' if med_winner == d1_code else '' }">{format_sec(d1_med)}</td>
                                    <td style="padding: 8px; text-align: center; { 'color: #ffd700; font-weight: bold; background-color: rgba(255,215,0,0.08); border-radius: 4px;' if med_winner == d2_code else '' }">{format_sec(d2_med)}</td>
                                </tr>
                                <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                                    <td style="padding: 8px 0; font-weight: 600;">Race Median</td>
                                    <td style="padding: 8px; text-align: center; { 'color: #00ff80; font-weight: bold; background-color: rgba(0,255,128,0.1); border-radius: 4px;' if race_winner == d1_code else '' }">{format_sec(d1_race)} <span style="font-size:0.75rem; color:#a0a0a0;">({d1_row.get('Race Compound', '-')})</span></td>
                                    <td style="padding: 8px; text-align: center; { 'color: #00ff80; font-weight: bold; background-color: rgba(0,255,128,0.1); border-radius: 4px;' if race_winner == d2_code else '' }">{format_sec(d2_race)} <span style="font-size:0.75rem; color:#a0a0a0;">({d2_row.get('Race Compound', '-')})</span></td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; font-weight: 600;">Consistency (Std Dev)</td>
                                    <td style="padding: 8px; text-align: center; { 'color: #00bfff; font-weight: bold; background-color: rgba(0,191,255,0.1); border-radius: 4px;' if consistency_winner == d1_code else '' }">{format_std(d1_std)}</td>
                                    <td style="padding: 8px; text-align: center; { 'color: #00bfff; font-weight: bold; background-color: rgba(0,191,255,0.1); border-radius: 4px;' if consistency_winner == d2_code else '' }">{format_std(d2_std)}</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

except Exception as e:
    st.error(f"An error occurred while processing the session data: {e}\n\n"
             "It's possible the session hasn't happened yet, or data is not fully published by the FIA.")
