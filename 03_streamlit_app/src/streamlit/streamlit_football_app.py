import streamlit as st
import logging
import pandas as pd

if "base_url" not in st.session_state:
    st.session_state["base_url"] = (
        "https://api-cl-hs-v2-czazbwf9bvencbe5.japaneast-01.azurewebsites.net"
    )

logging.basicConfig(
    filename="football_app.log",
    level=logging.INFO,
)

st.set_page_config(
    page_title="Football App",
    page_icon=":material/sports_football:",
)

page_1 = st.Page("page1.py", title="팀 선수 명단", icon=":material/trophy:")
page_2 = st.Page("page2.py", title="팀 통계", icon=":material/star_border:b")

pg = st.navigation([page_1, page_2])
pg.run()
