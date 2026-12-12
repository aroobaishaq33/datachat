"""DataChat: ask questions about a CSV file in plain English."""
import os
import sys

sys.path.insert(0, "src")

MAX_ROWS = 100000


def main():
    # Imported here so the sandbox's child process stays light.
    import pandas as pd
    import streamlit as st
    from profiler import convert_date_columns, profile_dataframe, profile_to_text

    # On Streamlit Cloud the key comes from the app's secrets, not from .env.
    try:
        os.environ.setdefault("GEMINI_API_KEY", st.secrets["GEMINI_API_KEY"])
    except Exception:
        pass
    from pipeline import answer_question
    st.set_page_config(page_title="DataChat")
    st.title("DataChat")
    st.warning(
        "Answers can be wrong. Always check the code shown. Do not use this tool for "
        "medical, legal or financial decisions, and do not upload sensitive files. "
        "Uploaded files are not stored."
    )

    uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
    if uploaded is None:
        st.info("Upload a CSV file to start.")
        st.stop()

    try:
        df = convert_date_columns(pd.read_csv(uploaded))
    except Exception:
        st.error("Could not read this file as a CSV. Please check the file and try again.")
        st.stop()

    if df.empty:
        st.error("The file has no rows.")
        st.stop()
    if len(df) > MAX_ROWS:
        st.warning(f"Large file: using the first {MAX_ROWS:,} rows.")
        df = df.head(MAX_ROWS)

    profile_text = profile_to_text(profile_dataframe(df))
    st.success(f"Loaded {len(df):,} rows and {df.shape[1]} columns.")
    with st.expander("Data profile"):
        st.text(profile_text)
    st.dataframe(df.head(5))

    question = st.text_input("Ask a question about your data")
    if st.button("Ask") and question.strip():
        with st.spinner("Thinking..."):
            out = answer_question(question.strip(), df, profile_text)
        if out["ok"]:
            st.subheader("Answer")
            st.write(out["answer"])
            st.caption(f"Answered in {out['latency']} s ({out['attempts']} attempt(s)).")
            with st.expander("Code used", expanded=True):
                st.code(out["code"], language="python")
        else:
            st.error(out["message"])
            if out.get("code"):
                with st.expander("Last code tried"):
                    st.code(out["code"], language="python")

    st.subheader("Weekly revenue forecast")
    st.caption("Needs the columns InvoiceDate, Quantity and UnitPrice.")
    if st.button("Forecast next week"):
        try:
            from forecast import evaluate, forecast_next_week, weekly_revenue

            weekly = weekly_revenue(df)
            if len(weekly) < 20:
                st.error("At least 20 full weeks of data are needed to forecast.")
            else:
                result = evaluate(weekly)
                value = forecast_next_week(weekly, result["alpha"])
                st.metric("Forecast for the next week", f"{value:,.2f}")
                st.write(
                    f"Average test error (MAE): model {result['mae_model']['test']:,.2f}, "
                    f"naive baseline {result['mae_naive']['test']:,.2f}."
                )
                if not result["model_beats_naive_on_test"]:
                    st.warning(
                        "The model did not beat the naive baseline (repeating last "
                        "week), so do not rely on this forecast."
                    )
        except Exception:
            st.error("Could not forecast from this file. Check the columns listed above.")


if __name__ == "__main__":
    main()