import streamlit as st
from PIL import Image

try:
    from streamlit_paste_button import paste_image_button as pbutton
except ImportError:
    pbutton = None

st.set_page_config(page_title="Trading Journal", layout="wide")

# --- CUSTOM CSS ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    
    /* Header Styling */
    .title-text {
        font-size: 32px;
        font-weight: 800;
        letter-spacing: 1px;
        color: #ffffff;
        margin-bottom: 20px;
    }

    /* Row Numbering Styling */
    .row-number {
        background-color: #1f2937;
        color: #58a6ff;
        font-family: monospace;
        font-weight: bold;
        padding: 5px 12px;
        border-radius: 5px;
        border: 1px solid #30363d;
        font-size: 18px;
    }

    .status-badge {
        font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 4px;
        margin-bottom: 4px; display: inline-block; color: white;
    }
    .buy-bg { background-color: #238636; }
    .sell-bg { background-color: #da3633; }
    .win-bg { background-color: #2ea043; border: 1px solid white; }
    .loss-bg { background-color: #f85149; border: 1px solid white; }

    /* Compact Layout Tweaks */
    .stSelectbox label, .stTextArea label, .stFileUploader label { display: none !important; }
    [data-testid="stVerticalBlock"] { gap: 0rem; }
    hr { border: 0.5px solid #30363d; margin: 15px 0; }
    </style>
    """, unsafe_allow_html=True)

def main():
    # --- PAGE TITLE ---
    st.markdown('<div class="title-text">📓 TRADING JOURNAL</div>', unsafe_allow_html=True)

    asset_list = ["EURUSD", "GBPUSD", "XAUUSD", "BTCUSD", "US500", "NAS100", "US30", "AUDUSD", "NZDUSD", "EURJPY", "GBPJPY"]
    tf_list = ["M", "W", "D", "4H", "1H", "30M", "15M", "5M", "1M"]
    sessions = ["London", "New York", "Asia", "Overlap"]
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    results = ["WIN", "LOSS", "B.E", "Running"]

    if 'rows_count' not in st.session_state:
        st.session_state.rows_count = 2

    # --- CONTROLS ---
    c1, c2 = st.columns([1, 3])
    with c1:
        sort_option = st.selectbox("Sort", ["Entry Order", "Result", "Pair", "Day", "Session"])
    
    trade_indices = list(range(st.session_state.rows_count))

    # Sorting Logic
    if sort_option == "Result":
        rank = {"WIN": 0, "B.E": 1, "Running": 2, "LOSS": 3}
        trade_indices.sort(key=lambda x: rank.get(st.session_state.get(f"res_{x}", "Running"), 99))
    elif sort_option == "Pair":
        trade_indices.sort(key=lambda x: st.session_state.get(f"p_{x}", "EURUSD"))
    elif sort_option == "Day":
        day_rank = {d: i for i, d in enumerate(days)}
        trade_indices.sort(key=lambda x: day_rank.get(st.session_state.get(f"day_{x}", "Monday"), 0))
    elif sort_option == "Session":
        sess_rank = {s: i for i, s in enumerate(sessions)}
        trade_indices.sort(key=lambda x: sess_rank.get(st.session_state.get(f"ses_{x}", "London"), 0))

    st.markdown("---")

    # --- JOURNAL TABLE ROWS ---
    for display_idx, r in enumerate(trade_indices):
        
        # Grid layout for the row
        h_cols = st.columns([0.4, 1.5, 1, 1, 1, 1])
        
        with h_cols[0]:
            # Simple Numeric Indexing instead of Text
            st.markdown(f'<div style="margin-top:10px;"><span class="row-number">{r+1:02d}</span></div>', unsafe_allow_html=True)
            
        with h_cols[1]:
            st.selectbox("Asset", asset_list, key=f"p_{r}")
            
        with h_cols[2]:
            side = st.session_state.get(f"s_{r}", "BUY")
            bg = "buy-bg" if side == "BUY" else "sell-bg"
            st.markdown(f'<span class="status-badge {bg}">{side}</span>', unsafe_allow_html=True)
            st.selectbox("Side", ["BUY", "SELL"], key=f"s_{r}")
            
        with h_cols[3]:
            st.selectbox("Ses", sessions, key=f"ses_{r}")
            
        with h_cols[4]:
            st.selectbox("Day", days, key=f"day_{r}")
            
        with h_cols[5]:
            res = st.session_state.get(f"res_{r}", "Running")
            res_bg = "win-bg" if res == "WIN" else "loss-bg" if res == "LOSS" else ""
            if res_bg:
                st.markdown(f'<span class="status-badge {res_bg}">{res}</span>', unsafe_allow_html=True)
            st.selectbox("Res", results, key=f"res_{r}")

        # Analysis/Images Row
        t_cols = st.columns([0.4, 1.12, 1.12, 1.12, 1.12, 1.12])
        for t in range(5):
            with t_cols[t+1]: # Offset by 1 to align with inputs
                st.selectbox(f"TF_{r}_{t}", tf_list, index=t+2, key=f"tf_{r}_{t}")
                if pbutton:
                    paste_btn = pbutton(label="PASTE", key=f"paste_{r}_{t}")
                    if paste_btn and paste_btn.image_data is not None:
                        st.image(paste_btn.image_data, use_container_width=True)
                else:
                    files = st.file_uploader("Up", key=f"up_{r}_{t}", accept_multiple_files=True)
                    if files:
                        for f in files: st.image(Image.open(f), use_container_width=True)

        st.text_area("Notes", placeholder="Notes/Reflection...", key=f"ref_{r}", height=60)
        st.markdown("<hr>", unsafe_allow_html=True)

    # --- ADD BUTTON ---
    st.button("➕ Add New Entry", use_container_width=True, on_click=lambda: st.session_state.update({"rows_count": st.session_state.rows_count + 1}))

if __name__ == "__main__":
    main()