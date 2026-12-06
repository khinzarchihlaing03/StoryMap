import streamlit as st
from uuid import uuid4
from storage import save_stories

from media_utils import (
    get_progress_label,
    get_media_type,
    format_progress
)


relationship_types = ["Friend","Family","Colleague","Enemy","Rival","Romance","Mentor","Ally","Unknown"]

def show_relationships(stories, story):

    st.title("Relationships")

    if story is None:
        st.warning("Please create a story first.")
        return

    progress_label = get_progress_label(story)
    st.caption("Media Type: " + get_media_type(story))

    st.caption("Active Story: " + story["title"])

    characters = story["characters"]

    if len(characters) < 2:
        st.warning("Please add at least two characters.")
        return

    # Get character IDs and names
    character_names = {}

    for character in characters:
        character_names[character["id"]] = character["name"]

    character_ids = list(character_names.keys())

    # Add relationship form
    with st.form("relationship_form_" + story["id"]):

        st.subheader("Add New Relationship")

        col1, col2 = st.columns(2)

        with col1:
            source = st.selectbox(
                "Character 1",
                character_ids,
                format_func=lambda cid: character_names[cid]
            )

        with col2:
            target = st.selectbox(
                "Character 2",
                character_ids,
                index=1,
                format_func=lambda cid: character_names[cid]
            )

        relationship_type = st.selectbox(
            "Relationship Type",
            relationship_types
        )

        chapter = st.number_input(
            f"Revealed in {progress_label}",
            min_value=1,
            max_value=story["total_chapters"],
            value=1
        )

        description = st.text_area(
            "Relationship Description"
        )

        submitted = st.form_submit_button(
            "Add Relationship"
        )

    # Save relationship
    if submitted:

        duplicate = False
        first_chapter = 1

        for character in characters:
            if character["id"] in [source, target]:
                first_chapter = max(
                    first_chapter,
                    character["first_chapter"]
                )

        for relationship in story["relationships"]:

            same_pair = (
                {relationship["source"], relationship["target"]}
                == {source, target}
            )

            if (
                same_pair
                and relationship["type"] == relationship_type
                and relationship["chapter"] == chapter
            ):
                duplicate = True

        if source == target:
            st.error(
                "Please select two different characters."
            )

        elif chapter < first_chapter:
            st.error(
                "The relationship cannot appear before "
                "both characters are introduced."
            )

        elif duplicate:
            st.error("This relationship already exists.")

        else:

            new_relationship = {
                "id": str(uuid4()),
                "source": source,
                "target": target,
                "type": relationship_type,
                "chapter": int(chapter),
                "description": description
            }

            story["relationships"].append(
                new_relationship
            )

            save_stories(stories)

            st.success("Relationship added successfully!")

    st.divider()

    # Display saved relationships
    st.subheader("Relationship Collection")

    st.metric(
        "Total Relationships",
        len(story["relationships"])
    )

    if not story["relationships"]:
        st.info("No relationships added yet.")

    for relationship in story["relationships"]:

        rid = relationship["id"]

        source_name = character_names.get(
            relationship["source"], "Unknown"
        )

        target_name = character_names.get(
            relationship["target"], "Unknown"
        )

        with st.container(border=True):

            st.subheader(
                source_name + " — " + target_name
            )

            col1, col2 = st.columns(2)

            col2.write(
               "Revealed at: "
               + format_progress(
                  story,
                  relationship["chapter"]
               )
            )

            col2.write(
                "Chapter: " + str(relationship["chapter"])
            )

            st.write(relationship["description"])

            # Delete relationship
            confirm = st.checkbox(
                "Confirm deletion",
                key="confirm_" + rid
            )

            if st.button(
                "Delete Relationship",
                key="delete_" + rid,
                disabled=not confirm
            ):

                story["relationships"].remove(
                    relationship
                )

                save_stories(stories)

                st.rerun()
