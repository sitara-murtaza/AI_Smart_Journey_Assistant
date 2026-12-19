    with st.container(border=True):
        st.markdown(f"### {details['origin']} to {details['destination']}")
        st.caption(
            f"{details['start_date']}  |  {details['duration']} days  |  "
            f"{details['travelers']} travelers"
        )
        st.divider()
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Total budget", f"{details['budget']:,} {details['currency']}")
        with c2:
            st.metric("Trip duration", f"{details['duration']} days")
        with c3:
            st.metric("Travel style", details["travel_style"])

    with st.container(border=True):
        st.markdown("### Your complete travel plan")
        st.markdown(st.session_state.journey_result)

    st.download_button(
        label="Download travel itinerary",
        data=st.session_state.journey_result,
        file_name="my_travel_itinerary.md",
        mime="text/markdown",
        use_container_width=True
    )

# =====================================================
# 10. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    Thoughtful planning for journeys worth remembering.
    <br><br>
    JOURNEY STUDIO
</div>
""", unsafe_allow_html=True)
