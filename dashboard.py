
import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="PRINTSYNC",
    page_icon="🖨️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================
# DESIGN
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #080F1E;
    color: #F1F5FC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #F5F8FF !important;
}

p, label {
    color: #DCE7F5;
}

[data-testid="stSidebar"] {
    background-color: #101D32;
    border-right: 1px solid #30435E;
}

[data-testid="stMetric"] {
    background-color: #192B45;
    border: 1px solid #3A5271;
    padding: 20px;
    border-radius: 15px;
}

[data-testid="stMetricLabel"] {
    color: #C6D7EA !important;
}

[data-testid="stMetricValue"] {
    color: #5DD9FF !important;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #172943;
    border: 1px solid #3A5271;
    border-radius: 15px;
}

div[data-baseweb="select"] > div {
    background-color: #1B2D47;
    border: 1px solid #49617F;
}

div[data-baseweb="select"] span {
    color: #FFFFFF !important;
}

.stButton button,
.stDownloadButton button {
    background-color: #176B91;
    color: white !important;
    border: 1px solid #55C8F0;
    border-radius: 9px;
    font-weight: bold;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background-color: #218BB5;
    color: white !important;
}

.stTabs [data-baseweb="tab"] {
    color: #DCE7F5 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #344C6B;
    border-radius: 12px;
}

[data-testid="stCaptionContainer"] {
    color: #B7C9DE !important;
}

hr {
    border-color: #30435E;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# LOAD DATA
# =====================================

@st.cache_data
def load_data():
    return pd.read_csv("simulation_results.csv")


if not Path("simulation_results.csv").exists():
    st.error("Simulation results file was not found.")
    st.warning("Please run main.py first.")
    st.stop()

data = load_data()

if st.sidebar.button("↻ Refresh Simulation Data"):
    load_data.clear()
    st.rerun()


# =====================================
# CONSTANTS AND FUNCTIONS
# =====================================

methods = ["Race Condition", "Mutex", "Semaphore"]


def get_method_data(method):
    return data[data["Mode"] == method].copy()


def get_last_event(thread_name, method_data):
    thread_data = method_data[
        method_data["Thread"] == thread_name
    ]

    if thread_data.empty:
        return "No recorded events", "-"

    last = thread_data.iloc[-1]

    return last["Event"], last["Time"]


def show_thread_card(thread_name, method_data):

    event, event_time = get_last_event(
        thread_name,
        method_data
    )

    with st.container(border=True):

        st.caption("THREAD MONITOR")

        st.subheader(f"🖥️ {thread_name}")

        st.markdown("**LAST RECORDED EVENT**")

        st.info(event)

        st.caption(
            f"Recorded time: {event_time} seconds"
        )


def show_event_table(table_data):

    st.dataframe(
        table_data,
        hide_index=True,
        width="stretch"
    )


# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.markdown("# 🖨️ PRINTSYNC")

    st.caption("THREAD CONTROL CENTER")

    st.divider()

    st.markdown("### NAVIGATION")

    page = st.radio(
        "Choose Page",
        [
            "Overview",
            "Thread Monitor",
            "Synchronization Lab",
            "Activity Timeline",
            "Event Logs"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### SYSTEM INFORMATION")

    st.success("DATA LOADED")

    st.caption("Printer Management System")
    st.caption("2 Threads  •  1 Printer")
    st.caption("3 Synchronization Methods")


# =====================================
# HEADER
# =====================================

st.title("🖨️ PRINTSYNC")

st.caption("THREAD SYNCHRONIZATION CONTROL CENTER")

st.write(
    "Monitor shared printer access and analyze "
    "thread synchronization."
)

st.divider()


# =====================================
# PAGE 1: OVERVIEW
# =====================================

if page == "Overview":

    st.subheader("SYSTEM OVERVIEW")

    col1, col2, col3 = st.columns(3)

    col1.metric("TOTAL THREADS", "02")
    col2.metric("SHARED PRINTERS", "01")
    col3.metric("METHODS TESTED", "03")

    st.divider()

    st.subheader("SYNCHRONIZATION METHODS")

    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.error("⚠️ RACE CONDITION")
            st.write(
                "Two threads may access the shared "
                "printer at the same time."
            )

    with c2:
        with st.container(border=True):
            st.info("🔒 MUTEX")
            st.write(
                "A lock allows only one thread to "
                "use the printer at a time."
            )

    with c3:
        with st.container(border=True):
            st.success("🛡️ SEMAPHORE")
            st.write(
                "Controls how many threads can access "
                "the shared resource."
            )

    st.divider()

    st.subheader("EVENT ANALYTICS")

    event_counts = (
        data.groupby("Mode")
        .size()
        .reindex(methods, fill_value=0)
        .reset_index(name="Events")
    )

    chart = alt.Chart(event_counts).mark_bar(
        cornerRadiusTopLeft=8,
        cornerRadiusTopRight=8
    ).encode(
        x=alt.X(
            "Mode:N",
            title="Synchronization Method",
            sort=methods
        ),
        y=alt.Y(
            "Events:Q",
            title="Recorded Events"
        ),
        color=alt.Color(
            "Mode:N",
            scale=alt.Scale(
                domain=methods,
                range=["#F17B83", "#55D6FF", "#B99AFF"]
            ),
            legend=None
        ),
        tooltip=["Mode", "Events"]
    ).properties(height=320)

    st.altair_chart(chart, width="stretch")

    st.caption(
        "Analytics are based on the recorded simulation results."
    )


# =====================================
# PAGE 2: THREAD MONITOR
# =====================================

elif page == "Thread Monitor":

    st.subheader("THREAD MONITOR")

    st.write(
        "Review the latest recorded activity of each thread."
    )

    selected_method = st.selectbox(
        "SELECT SYNCHRONIZATION METHOD",
        methods
    )

    method_data = get_method_data(selected_method)

    st.divider()

    st.subheader("PRINTER ACCESS MONITOR")

    col1, col2 = st.columns(2)

    with col1:
        show_thread_card("Thread 1", method_data)

    with col2:
        show_thread_card("Thread 2", method_data)

    st.divider()

    st.subheader("PRINTER INFORMATION")

    p1, p2 = st.columns(2)

    p1.metric("SHARED RESOURCE", "1 Printer")

    p2.metric("RECORDED EVENTS", len(method_data))

    st.info(
        "These cards show the last recorded event from "
        "the completed simulation, not a live printer status."
    )

    st.subheader("THREAD EVENT DETAILS")

    show_event_table(method_data)


# =====================================
# PAGE 3: SYNCHRONIZATION LAB
# =====================================

elif page == "Synchronization Lab":

    st.subheader("SYNCHRONIZATION LAB")

    st.write(
        "Compare how different synchronization methods "
        "manage access to the shared printer."
    )

    tab1, tab2, tab3 = st.tabs(
        ["⚠️ Race Condition", "🔒 Mutex", "🛡️ Semaphore"]
    )

    with tab1:

        st.error("RACE CONDITION")

        st.write(
            "Without proper synchronization, both threads "
            "may check that the printer is available "
            "before either one starts printing."
        )

        st.subheader("RECORDED EVENTS")

        show_event_table(
            get_method_data("Race Condition")
        )

    with tab2:

        st.info("MUTEX SYNCHRONIZATION")

        st.write(
            "A mutex lock protects the shared printer. "
            "Only the thread holding the lock can print."
        )

        st.subheader("RECORDED EVENTS")

        show_event_table(
            get_method_data("Mutex")
        )

    with tab3:

        st.success("SEMAPHORE SYNCHRONIZATION")

        st.write(
            "A semaphore with a value of one allows "
            "only one thread to access the printer at a time."
        )

        st.subheader("RECORDED EVENTS")

        show_event_table(
            get_method_data("Semaphore")
        )


# =====================================
# PAGE 4: ACTIVITY TIMELINE
# =====================================

elif page == "Activity Timeline":

    st.subheader("ACTIVITY TIMELINE")

    st.write(
        "Explore the recorded sequence of thread events."
    )

    selected_method = st.selectbox(
        "FILTER BY METHOD",
        ["All Methods"] + methods
    )

    if selected_method == "All Methods":
        activity = data.copy()
    else:
        activity = get_method_data(selected_method)

    activity = activity.reset_index(drop=True)

    activity["Sequence"] = range(
        1, len(activity) + 1
    )

    if not activity.empty:

        timeline = alt.Chart(activity).mark_circle(
            size=220
        ).encode(
            x=alt.X(
                "Sequence:Q",
                title="Event Sequence"
            ),
            y=alt.Y(
                "Thread:N",
                title="Thread"
            ),
            color=alt.Color(
                "Mode:N",
                title="Method",
                scale=alt.Scale(
                    domain=methods,
                    range=["#F17B83", "#55D6FF", "#B99AFF"]
                )
            ),
            shape=alt.Shape(
                "Event:N",
                title="Event"
            ),
            tooltip=[
                "Mode",
                "Thread",
                "Event",
                "Time",
                "Sequence"
            ]
        ).properties(height=400)

        st.altair_chart(
            timeline,
            width="stretch"
        )

        st.divider()

        st.subheader("THREAD EVENT COUNTS")

        thread_counts = (
            activity.groupby(["Thread", "Event"])
            .size()
            .reset_index(name="Count")
        )

        show_event_table(thread_counts)

    else:
        st.warning("No events found for this method.")


# =====================================
# PAGE 5: EVENT LOGS
# =====================================

elif page == "Event Logs":

    st.subheader("SYSTEM EVENT LOGS")

    st.write(
        "Review and download the recorded simulation data."
    )

    selected_method = st.selectbox(
        "FILTER BY METHOD",
        ["All Methods"] + methods
    )

    if selected_method == "All Methods":
        logs = data.copy()
    else:
        logs = get_method_data(selected_method)

    st.metric("DISPLAYED EVENTS", len(logs))

    st.divider()

    st.subheader("THREAD ACTIVITY SUMMARY")

    col1, col2 = st.columns(2)

    with col1:
        show_thread_card("Thread 1", logs)

    with col2:
        show_thread_card("Thread 2", logs)

    st.divider()

    st.subheader("COMPLETE EVENT HISTORY")

    show_event_table(logs)

    csv_file = logs.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ DOWNLOAD EVENT LOGS",
        data=csv_file,
        file_name="printer_event_logs.csv",
        mime="text/csv"
    )


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "PRINTSYNC  •  THREAD SYNCHRONIZATION PROJECT"
)
