import streamlit as st
from uuid import uuid4
from storage import save_stories
from media_utils import get_saved_progress

from media_utils import (
    get_media_type,
    get_progress_label,
    format_progress
)

def show_timeline(stories, story):

    st.title("Story Timeline")

    if story is None:
        st.warning("Please create a story first.")
        return

    progress_label = get_progress_label(story)

    st.caption("Active Story: " + story["title"])
    st.caption("Media Type: " + get_media_type(story))
    characters = story["characters"]
    relationships = story["relationships"]

    # Event categories
    event_types = [
        "Important Event",
        "Meeting",
        "Conflict",
        "Discovery",
        "Adventure",
        "Relationship Change",
        "Other"
    ]

    # Add new event
    with st.expander("Add New Event"):

        with st.form("event_form", clear_on_submit=True):

            title = st.text_input("Event Title")

            chapter = st.number_input(
                f"Event {progress_label}",
                min_value=1,
                max_value=story["total_chapters"],
                value=1
            )

            event_type = st.selectbox(
                "Event Type", event_types
            )

            description = st.text_area(
                "Event Description"
            )

            submitted = st.form_submit_button(
                "Add Event"
            )

            if submitted:

                if not title.strip():
                    st.error("Please enter an event title.")

                else:

                    event = {
                        "id": str(uuid4()),
                        "title": title.strip(),
                        "chapter": int(chapter),
                        "type": event_type,
                        "description": description
                    }

                    story["events"].append(event)
                    save_stories(stories)

                    st.success("Event added!")

    st.divider()

    # Spoiler-free filtering
    current_chapter = st.number_input(
        f"Show Timeline Up To {progress_label}",
        min_value=0,
        max_value=story["total_chapters"],
        value=get_saved_progress(story),
        key=f"timeline_{story['id']}_{get_saved_progress(story)}"
    )

    character_names = {}

    for character in characters:
        character_names[character["id"]] = character["name"]

    # Combine all timeline information
    timeline = []

    # Character first appearances
    for character in characters:

        timeline.append({
            "chapter": character["first_chapter"],
            "title": character["name"] + " appears",
            "type": "Character Introduction",
            "description": "",
            "id": None
        })

    # Relationship events
    for relationship in relationships:

        source = character_names.get(
            relationship["source"], "Unknown"
        )

        target = character_names.get(
            relationship["target"], "Unknown"
        )

        timeline.append({
            "chapter": relationship["chapter"],
            "title": source + " — " + target,
            "type": relationship["type"],
            "description": relationship["description"],
            "id": None
        })

    # User-created events
    for event in story["events"]:
        timeline.append(event)

    # Sort events by chapter
    timeline.sort(key=lambda event: event["chapter"])

    # Filter future events
    visible_events = []

    for event in timeline:

        if event["chapter"] <= current_chapter:
            visible_events.append(event)

    st.metric("Visible Events", len(visible_events))

    st.subheader("Timeline")

    if not visible_events:
        st.info("No events revealed in this chapter yet.")

    last_chapter = None

    for event in visible_events:

        if event["chapter"] != last_chapter:

            st.header(
                format_progress(story, event["chapter"])
            )

            last_chapter = event["chapter"]

        with st.container(border=True):

            st.subheader(event["title"])
            st.caption(event["type"])
            st.write(event["description"])

            # Delete manually added events
            if event["id"] is not None:

                if st.button(
                    "Delete Event",
                    key="delete_event_" + event["id"]
                ):

                    story["events"].remove(event)
                    save_stories(stories)
                    st.rerun()
