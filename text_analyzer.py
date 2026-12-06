import streamlit as st
import pandas as pd
import plotly.express as px
import re

from itertools import combinations
from uuid import uuid4
from storage import save_stories

from media_utils import (
    get_media_type,
    get_progress_label
)

# Count character mentions
def count_mentions(text, name):

    pattern = r"\b" + re.escape(name) + r"\b"

    matches = re.findall(
        pattern,
        text,
        re.IGNORECASE
    )

    return len(matches)


# Analyze character co-occurrence
def analyze_text(text, characters):

    mentions = {}
    connections = {}

    sentences = re.split(
        r"[.!?။\n]+",
        text
    )

    # Count character names
    for character in characters:

        name = character["name"]

        mentions[name] = count_mentions(
            text, name
        )

    # Find characters in each sentence
    for sentence in sentences:

        found = []

        for character in characters:

            name = character["name"]

            if count_mentions(sentence, name) > 0:
                found.append(name)

        # Create character pairs
        for first, second in combinations(found, 2):

            pair = tuple(sorted([first, second]))

            if pair in connections:
                connections[pair] += 1

            else:
                connections[pair] = 1

    return mentions, connections


# Main text analyzer page
def show_text_analyzer(stories, story):

    st.title("Story Text Analyzer")

    if story is None:
        st.warning("Please create a story first.")
        return

    progress_label = get_progress_label(story)

    st.caption("Active Story: " + story["title"])

    st.caption("Media Type: " + get_media_type(story))

    if not story["characters"]:
        st.warning("Please add characters first.")
        return

    st.write(
        "Analyze character mentions and discover "
        "possible connections in your story."
    )

    chapter = st.number_input(
        f"{progress_label} to Analyze",
        min_value=1,
        max_value=story["total_chapters"],
        value=1
    )

    # Only use characters revealed by this chapter
    characters = []

    for character in story["characters"]:

        if character["first_chapter"] <= chapter:
            characters.append(character)

    if not characters:
        st.info("No characters available in this chapter.")
        return

    # Select input method
    input_method = st.radio(
        "Input Method",
        ["Paste Text", "Upload TXT File"],
        horizontal=True
    )

    text = ""

    if input_method == "Paste Text":

        text = st.text_area(
            "Enter Story Text",
            height=250,
            placeholder=(
                "Paste a chapter, episode summary, "
                "movie transcript, or script here..."
            )
        )

    else:

        uploaded_file = st.file_uploader(
            "Upload a text file",
            type=["txt"]
        )

        if uploaded_file is not None:

            try:
                text = uploaded_file.getvalue().decode(
                    "utf-8-sig"
                )

                st.success("File loaded successfully.")

            except UnicodeDecodeError:

                st.error("Please upload a UTF-8 text file.")

    if not text.strip():

        st.info("Enter some text to start analyzing.")
        return

    # Analyze text
    mentions, connections = analyze_text(
        text, characters
    )

    st.divider()

    # Summary
    detected = 0

    for count in mentions.values():

        if count > 0:
            detected += 1

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Characters Detected",
        detected
    )

    col2.metric(
        "Total Mentions",
        sum(mentions.values())
    )

    col3.metric(
        "Possible Connections",
        len(connections)
    )

    # Character mention chart
    st.subheader("Character Mentions")

    mention_data = []

    for name, count in mentions.items():

        mention_data.append({
            "Character": name,
            "Mentions": count
        })

    df = pd.DataFrame(mention_data)

    df = df.sort_values(
        "Mentions",
        ascending=False
    )

    fig = px.bar(
        df,
        x="Character",
        y="Mentions",
        color="Character",
        text="Mentions"
    )

    fig.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        df,
        hide_index=True
    )

    st.divider()

    # Relationship suggestions
    st.subheader("Possible Character Connections")

    st.caption(
        "These suggestions are based on characters "
        "appearing in the same sentence."
    )

    if not connections:
        st.info("No character connections detected.")
        return

    sorted_connections = sorted(
        connections.items(),
        key=lambda item: item[1],
        reverse=True
    )

    character_ids = {}

    for character in characters:

        character_ids[character["name"]] = character["id"]

    relationship_types = [
        "Unknown",
        "Friend",
        "Family",
        "Colleague",
        "Enemy",
        "Rival",
        "Romance",
        "Mentor",
        "Ally"
    ]

    # Show each suggested character pair
    for index, (pair, count) in enumerate(
        sorted_connections
    ):

        first, second = pair

        source = character_ids[first]
        target = character_ids[second]

        with st.container(border=True):

            st.subheader(first + " — " + second)

            st.write(
                "Shared sentences:", count
            )

            # Check existing relationship
            exists = False

            for relationship in story["relationships"]:

                if (
                    {
                        relationship["source"],
                        relationship["target"]
                    } == {source, target}
                    and relationship["chapter"] == chapter
                ):
                    exists = True

            if exists:

                st.caption(
                    "A relationship already exists "
                    "for this pair in this chapter."
                )

            else:

                selected_type = st.selectbox(
                    "Confirm Relationship Type",
                    relationship_types,
                    key=f"type_{story['id']}_{chapter}_{source}_{target}"
                )

                if st.button(
                    "Save to Relationship Map",
                    key=f"save_{story['id']}_{chapter}_{source}_{target}"
                ):

                    new_relationship = {
                        "id": str(uuid4()),
                        "source": source,
                        "target": target,
                        "type": selected_type,
                        "chapter": int(chapter),
                        "description": (
                            "Added from text analysis. "
                            "Shared sentences: " + str(count)
                        )
                    }

                    story["relationships"].append(
                        new_relationship
                    )

                    save_stories(stories)

                    st.rerun()

    st.divider()

    # Export analysis
    st.download_button(
        "Download Analysis CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name="character_mentions.csv",
        mime="text/csv"
    )
